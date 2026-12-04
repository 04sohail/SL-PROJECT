# Sign language POC (ASL, English)

Run:  ./venv/bin/uvicorn app:app --port 8765   then open http://localhost:8765

Pipeline: text -> sl/pipeline.py translate (dictionary) -> plan (found / gap / dropped)
-> blend clips (eased transitions, rest pose between sentences) -> sl/render.py (2D avatar, OpenCV) -> mp4 (ffmpeg).

Data: 38 signs, one clip each, from SorensenAI/asl-citizen-poses (ASL Citizen, MediaPipe poses).
Rebuild library: python3 fetch_poses.py ; ./venv/bin/python sl/build_library.py raw library

Limits: research-licence data, internal demo only. Not verified by Deaf signers. English word order, no sign grammar,
2D avatar, rough hands and face. Word list in sl/pipeline.py (WORDS).
