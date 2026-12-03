from fastapi import HTTPException

from scd_shared.runtime import make_app


async def ready():
    return {"debate_implementation": False, "evidence_integrated": False}


app = make_app("ideation", ready)


@app.post("/generate")
async def generate():
    raise HTTPException(501, "Evidence-backed debate begins in Phase 4")
