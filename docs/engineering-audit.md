# Engineering foundation inventory

This is a module/interface inventory, not a full security or correctness audit.

| Module | Responsibility | Remaining boundary |
|---|---|---|
| engine | Local narrated title slides | No shot compositing |
| planner | Ollama scene planning | Live model required |
| research | Wikipedia discovery | Not a multi-source credibility engine |
| animation_render | Image motion | Not integrated into baseline CLI |
| motion_timeline | Frame actions and keyframes | Full editor integration pending |
| layered_motion | Layer composition | Production integration pending |
| reference_assets | Image ingestion and moodboards | Rights declarations need external evidence |
| temporal_quality | Frame comparison | Perceptual validation pending |
| video_providers | Provider routing and ComfyLocal | Live provider validation pending |
| visual_direction | Direction and routing | End-to-end integration pending |
| visual_quality | Frame and palette inspection | Human quality calibration pending |
| production_manifest / media_schema | Structural contracts | Source bibliography and actual shot rendering pending |
| asset_integrity | Local file hash and approval preflight | Not automatic in slide renderer |
| render_acceptance | Decode and subtitle checks | Not cinematic quality certification |
| yst | Local CLI | No distributed job scheduler |

## Foundation gate

Run environment_check.py, unit tests, local render smoke and benchmark. Preserve the environment and benchmark JSON as CI evidence. Ubuntu 24.04 and Python 3.12 are selected baseline versions; apt packages and action tags remain mutable. This is repeatable setup, not bit-identical reproducibility. No paid service is needed.
