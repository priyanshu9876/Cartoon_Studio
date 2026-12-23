# Existing data

V4 keeps the supplied jobs, metrics, events and plans tables. Idempotent table creation and metrics backfill run in app.py. Publishing tables remain in publishing.py. The new cast, style, voice, recording and export options are fields in film JSON with defaults. Original numeric role and setting IDs retain their meanings.

Use migrate.py only with a stopped, trusted local database. It requires free space for a full copy. A failed import may leave a sibling .importing folder for inspection. Check the reported unreadable IDs and compare history and playback with the old copy. Older jobs with no selected voice require Edit copy and a voice choice before a new render. Completed videos are unaffected. For partially rendered older projects, render an edited copy to avoid combining old and new artwork. Never replace the old application with this preview. The upload excluded actual history, media and local models.
