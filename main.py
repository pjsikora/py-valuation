# import cloudinary.api
# import cloudinary.uploader
from typing import List
import base64
from internal.open_ai import valuate_item, OPEN_AI_CLIENT, SHORT_ANSWER_TO_JSON_PROMPT, SHORT_ANSWER_TO_TEXT_PROMPT

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from openai import OpenAI

from config import settings
import cloudinary
from cloudinary.exceptions import Error as CloudinaryError
cloudinary.config(
    cloud_name=settings.cloudinary_cloud_name,
    api_key=settings.cloudinary_key,
    api_secret=settings.cloudinary_secret
)
from starlette.concurrency import run_in_threadpool

app = FastAPI()

PROMPT_TO_AI = SHORT_ANSWER_TO_TEXT_PROMPT

# app.mount("/static", StaticFiles(directory="static"), name="static")
# app.mount("/", StaticFiles(directory="static", html=True), name="static")


async def _upload_one_to_cloudinary(f: UploadFile) -> dict:
    data = await f.file
    # if not data:
    #     raise HTTPException(status_code=400, detail=f"{f.filename}: empty file.")


    def _upload():
        return cloudinary.uploader.upload(
            data,
            folder="py_valuation",                 # prefer 'folder' vs 'asset_folder' in most cases
            # use_filename=True,             # keep original filename metadata
            unique_filename=True,          # append a unique suffix if needed
            overwrite=False,               # safer for multi-file
            resource_type="image",
            # moderation="webpurify",        # requires WebPurify enabled on your account
        )

    try:
        # Cloudinary SDK is blocking; run it off the event loop
        res = await run_in_threadpool(lambda: _upload)
        return res
    except CloudinaryError as e:
        raise HTTPException(status_code=502, detail=f"{f.filename}: Cloudinary error: {str(e)}") from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"{f.filename}: unexpected error") from e




@app.get("/")
def read_index():
    return FileResponse("static/multiupload.html")


@app.post("/upload-images")
async def upload_images(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files.")

    content_blocks = [
        {"type": "text", "text": PROMPT_TO_AI},
    ]
    filenames = []

    for f in files:
        ct = (f.content_type or "").lower()
        if not ct.startswith("image/"):
            raise HTTPException(
                status_code=415, detail=f"Unknown file type: {ct or 'unknown'} (wymagane image/*)")
            
        res = await _upload_one_to_cloudinary(f)
        
        print("RES", res)
        
        
        data = await f.read()
        b64 = base64.b64encode(data).decode("utf-8")
        data_url = f"data:{ct};base64,{b64}"

        content_blocks.append(
            {"type": "text", "text": f"FILENAME:{f.filename}"})
        content_blocks.append(
            {"type": "image_url", "image_url": {"url": data_url}})
        filenames.append(f.filename)

    chat = OPEN_AI_CLIENT.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": content_blocks}],
        temperature=0
    )

    result_text = chat.choices[0].message.content

    return JSONResponse(
        content={
            "response": result_text.removeprefix("```html").removesuffix("```").strip()
        }
    )
