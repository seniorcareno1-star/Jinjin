"""YouTube uploader — intentionally not wired into Actions until OAuth setup and approval."""
import os, json, pathlib
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
R=pathlib.Path(__file__).resolve().parent
SCOPES=['https://www.googleapis.com/auth/youtube.upload']
def run():
    vals={k:os.getenv(k) for k in ('YOUTUBE_CLIENT_ID','YOUTUBE_CLIENT_SECRET','YOUTUBE_REFRESH_TOKEN')}
    if not all(vals.values()):raise RuntimeError('YouTube OAuth Secrets not configured')
    creds=Credentials(None,refresh_token=vals['YOUTUBE_REFRESH_TOKEN'],token_uri='https://oauth2.googleapis.com/token',client_id=vals['YOUTUBE_CLIENT_ID'],client_secret=vals['YOUTUBE_CLIENT_SECRET'],scopes=SCOPES)
    creds.refresh(Request())
    youtube=build('youtube','v3',credentials=creds)
    stories=json.loads((R/'stories.json').read_text(encoding='utf-8'))
    for key,story in stories.items():
        filename=R/'output'/f'{key}.mp4'
        if not filename.exists():raise RuntimeError(f'Video missing: {filename}')
        req=youtube.videos().insert(part='snippet,status',body={'snippet':{'title':story['title'],'description':story.get('description',''), 'categoryId':'24'},'status':{'privacyStatus':'unlisted','selfDeclaredMadeForKids':False}},media_body=MediaFileUpload(str(filename),mimetype='video/mp4',resumable=True))
        response=None
        while response is None:
            _,response=req.next_chunk()
        print('Uploaded video ID',response['id'])
if __name__=='__main__':run()
