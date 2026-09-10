# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

**Ash** is an offline survival assistant iOS app built with Flutter. It runs Gemma 4 (E2B or E4B variant, `.litertlm` format) fully on-device via LiteRT-LM + the `flutter_gemma` wrapper. The core feature is a RAG pipeline: user queries are embedded with MiniLM-L6-v2 (ONNX), retrieved via hybrid BM25 + cosine vector search (ObjectBox HNSW), fused with RRF, and injected into the Gemma prompt with inline `[N]` citation markers.

The app is iOS-only. There is no Android target.

## Common commands

**Flutter (run from project root):**
```bash
flutter pub get
flutter analyze
flutter test
flutter run --release -d <iphone-id> --dart-define=HUGGINGFACE_TOKEN=$HF_TOKEN
```

Release mode is mandatory — debug is too slow for inference and TTS streaming.

**After changing ObjectBox models** (e.g. `lib/services/chunk_entity.dart`):
```bash
dart run build_runner build
```
This regenerates `lib/objectbox.g.dart`.

**Build IPA for TestFlight:**
```bash
flutter build ipa --release --export-method=app-store --dart-define=HUGGINGFACE_TOKEN=$HF_TOKEN
./ios/fix_framework_plists.sh   # patches MinimumOSVersion — required or App Store Connect rejects with error 90208
```
Fixed IPA lands at `build/ios/ipa-fixed/ash.ipa`.

**iOS CocoaPods (after adding new plugins or after `flutter pub get`):**
```bash
cd ios && pod install && cd ..
```

**RAG pre-processing (Python, run from project root):**
```bash
pip install -r tools/rag_eval/requirements.txt
# Preprocess raw markdown into pack JSONs:
python3 tools/rag_preprocessor.py \
    --source <raw-markdown-dir> \
    --output assets/rag/packs \
    --model assets/models/minilm.onnx \
    --vocab assets/models/vocab.txt
```

**RAG evaluation pipeline:**
```bash
# Generate synthetic queries (needs API key in tools/rag_eval/.env):
python tools/rag_eval/generate_dataset.py --packs assets/rag/packs --output benchmark/dataset.json

# Run offline retrieval eval:
python tools/rag_eval/run_eval.py \
    --dataset benchmark/dataset.json \
    --packs assets/rag/packs \
    --model assets/models/minilm.onnx \
    --vocab assets/models/vocab.txt

# Smoke-test a single pack:
python tools/rag_eval/run_eval.py ... --filter-pack bleeding
```
Eval modes: `--mode hybrid` (default), `vector`, `bm25`.

## Architecture

### Service layer

`InferenceService` (`lib/services/inference_service.dart`) is the abstract interface the UI talks to. `GemmaInferenceService` (`lib/services/gemma_inference_service.dart`) is the only implementation. Both are created in `main.dart` and threaded into the widget tree via `AshApp`.

Key behaviors:
- **Engine lifecycle**: the resident `InferenceModel` (LiteRT-LM FFI) is kept warm between turns. Text-only mode is the default; the first image query triggers a vision encoder swap (~30 s). After `closeEngine()`, GPU is never used again in the session due to a Metal SIGSEGV on rebuild — subsequent loads fall back to CPU.
- **Persisted chat session**: `InferenceChat` lives across turns of the same `chatId`. Sampling params are baked at session creation, so changing temp/topK/topP triggers a session rebuild with history replay.
- **RAG query flow**: 2-pass adaptive retrieval — pass 1 embeds the raw prompt, pass 2 (fired on weak results) asks Gemma to rewrite it into a search-ready question, then retrieves again. The better-scoring pass wins. Live voice mode skips pass 2.

### RAG pipeline

1. **Embedding**: MiniLM-L6-v2 ONNX session (`flutter_onnxruntime`), custom BERT WordPiece tokenizer in Dart (`bert_tokenizer.dart`). Produces 384-dim L2-normalized vectors.
2. **Vector search**: ObjectBox HNSW index on `ChunkEntity.embedding` (cosine distance). Scoped by `_lensPackIds` when a pack lens is active.
3. **BM25 search**: `Bm25Search` (`bm25_search.dart`) — built lazily from all chunks in ObjectBox, invalidated on pack install/uninstall.
4. **Fusion**: Reciprocal Rank Fusion (`_rrfK = 60`) merges the two ranked lists.
5. **Context assembly**: chunks are threshold-filtered (cosine distance ≤ 0.65), budget-capped (~3000 chars), and injected as labeled `[1] ... [N]` blocks before the user prompt.

Pack data lives in `assets/rag/packs/` as JSON files (one per emergency topic). Each file contains pre-embedded chunks. 56 packs are bundled; the registry is `assets/rag/packs/packs_registry.json`.

### Streaming / token handling

LiteRT-LM on iOS does NOT strip `<end_of_turn>` and `<eos>` from the stream, and these markers arrive fragmented across tokens. `GemmaInferenceService.query()` maintains a rolling `pending` buffer and stops generation when it detects a full stop marker — without this, the model drifts into pretraining noise ("spits out different languages" bug).

### Key files

| File | Purpose |
|------|---------|
| `lib/services/inference_service.dart` | Abstract interface + all data types (`InferenceChunk`, `MessageSource`, `ReconfigureNeeds`, etc.) |
| `lib/services/gemma_inference_service.dart` | Full RAG + LiteRT-LM implementation |
| `lib/services/chunk_entity.dart` | ObjectBox entity with `@HnswIndex(dimensions: 384)` |
| `lib/services/bm25_search.dart` | BM25 sparse retrieval |
| `lib/services/bert_tokenizer.dart` | BERT WordPiece tokenizer (must mirror `tools/rag_preprocessor.py` exactly) |
| `lib/services/llm_model.dart` | `LlmModel` enum — E2B / E4B HuggingFace URLs |
| `lib/services/inference_settings.dart` | Per-chat tuning struct (temp, topK, topP, maxTokens, RAG on/off, thinking) |
| `lib/services/context_estimator.dart` | KV-cache utilization projection (drives the 85% warning banner) |
| `lib/screens/chat_screen.dart` | Main composer + message list |
| `lib/screens/live_voice_screen.dart` | Full-screen orb; STT → Gemma → sentence-by-sentence TTS |
| `tools/rag_preprocessor.py` | Offline tool: markdown → chunked + embedded pack JSONs |
| `tools/rag_eval/` | Python retrieval benchmark (see `tools/rag_eval/README.md`) |

### ObjectBox code generation

`lib/objectbox.g.dart` and `lib/objectbox-model.json` are generated. Run `dart run build_runner build` whenever `chunk_entity.dart` changes. Do not edit the `.g.dart` file directly.

### iOS entitlements

`ios/Runner/Runner.entitlements` must contain `Extended Virtual Addressing` and `Increased Memory Limit` — without both, iOS Jetsam silently kills the vision encoder during load. These require a **paid Apple Developer account**; free profiles cannot sign them.

### HuggingFace token

Passed at build time via `--dart-define=HUGGINGFACE_TOKEN=hf_...`. The token is optional (public models) but raises rate-limit headroom. Read from `const String.fromEnvironment('HUGGINGFACE_TOKEN')` in `main.dart`.
