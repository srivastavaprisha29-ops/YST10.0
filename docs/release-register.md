# Frozen integrated release requirements
Scope: local single-user topic-to-video studio. Public hosting and 360 minutes/day are not certified.
| Requirement | State |
|---|---|
| Topic/project input | integrated, browser verification pending |
| Live research/statistics | integrated, live provider validation pending |
| Grounded script and correction review | integrated, live semantic validation pending |
| Reviewed script to normalized narration | integrated in this branch, CI pending |
| Automatic meaningful visuals | exact audited chart integration in branch, CI pending; relevant imagery outstanding |
| Synchronized video and subtitles | integrated in this branch, CI pending |
| Preview and export | integrated in this branch, CI pending |
| Persistent status and recovery | partial; retry and stage tracking, restart recovery outstanding |
| Full browser acceptance | outstanding |
| Live AI and human quality acceptance | outstanding |
Manual dependencies: local runtime with FFmpeg/eSpeak/Ollama and a compatible model, research user agent, real neural voice assets with licensing if required, human review. No public deployment verified. No completion percentages until acceptance evidence is recorded.

PR25 merged after both branch workflows passed. Browser acceptance with deterministic research fixture and real media tools is added in this branch; CI pending. Live research and meaningful non-statistical imagery remain outstanding. Single-process drain lock prevents concurrent local rendering; interrupted-job recovery still requires confirmed stopped worker.

PR26 browser fixture acceptance and PR27 recovery tests passed on feature branches and merged. Opt-in local ComfyUI video provider integrated in this branch; actual model, workflow, rights and quality validation pending. Default remains charts/text cards. POSIX local runtime only.
