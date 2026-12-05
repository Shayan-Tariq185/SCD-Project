from fastapi import HTTPException

from scd_shared.runtime import make_app


async def ready():
    return {"workflow_implementation": False, "partner_services_integrated": False}


app = make_app("orchestrator", ready)


@app.post("/runs")
async def start_run():
    raise HTTPException(501, "Workflow implementation begins in Phase 4")
