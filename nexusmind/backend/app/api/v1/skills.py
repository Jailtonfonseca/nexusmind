"""Skills API endpoints."""

from typing import List, Optional, Dict, Any
from datetime import datetime
import time
import uuid
from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    SkillCreate,
    SkillUpdate,
    SkillResponse,
    SkillExecutionRequest,
    SkillExecutionResponse,
    SkillLogResponse,
    SkillStatus,
)


router = APIRouter(prefix="/skills", tags=["Skills"])


# In-memory skills storage
SKILLS: Dict[str, Dict[str, Any]] = {
    "web_search": {
        "id": "skill_web_search",
        "name": "web_search",
        "description": "Search the web for information",
        "enabled": True,
        "config": {"provider": "duckduckgo", "count": 5},
        "created_at": datetime.utcnow().isoformat(),
        "usage_count": 0,
        "last_used": None,
    },
    "calculator": {
        "id": "skill_calculator",
        "name": "calculator",
        "description": "Perform mathematical calculations",
        "enabled": True,
        "config": {"precision": 10},
        "created_at": datetime.utcnow().isoformat(),
        "usage_count": 0,
        "last_used": None,
    },
    "file_ops": {
        "id": "skill_file_ops",
        "name": "file_ops",
        "description": "Read, write, and manage files",
        "enabled": True,
        "config": {"workspace": "/workspace"},
        "created_at": datetime.utcnow().isoformat(),
        "usage_count": 0,
        "last_used": None,
    },
    "code_exec": {
        "id": "skill_code_exec",
        "name": "code_exec",
        "description": "Execute code in sandboxed environment",
        "enabled": True,
        "config": {"timeout": 30, "languages": ["python", "javascript"]},
        "created_at": datetime.utcnow().isoformat(),
        "usage_count": 0,
        "last_used": None,
    },
}

SKILL_LOGS: List[Dict[str, Any]] = []


async def execute_web_search(params: Dict[str, Any]) -> Dict[str, Any]:
    """Execute web search skill."""
    query = params.get("query", "")
    count = params.get("count", 5)

    # Simulated search results
    return {
        "results": [
            {"title": f"Result {i+1} for {query}", "url": f"https://example.com/result{i+1}", "snippet": f"This is a relevant result about {query}"}
            for i in range(min(count, 5))
        ],
        "count": count,
    }


async def execute_calculator(params: Dict[str, Any]) -> Dict[str, Any]:
    """Execute calculator skill."""
    expression = params.get("expression", "")

    try:
        allowed_chars = set("0123456789+-*/.() ")
        if all(c in allowed_chars for c in expression):
            result = eval(expression)
            return {"expression": expression, "result": result}
        else:
            return {"error": "Invalid expression"}
    except Exception as e:
        return {"error": str(e)}


async def execute_code(params: Dict[str, Any]) -> Dict[str, Any]:
    """Execute code skill."""
    code = params.get("code", "")
    language = params.get("language", "python")

    if language == "python":
        return {
            "language": language,
            "stdout": f"Simulated output for Python code:\n{code[:100]}...",
            "execution_time_ms": 50,
        }
    else:
        return {
            "language": language,
            "stdout": f"Simulated output for {language} code",
            "execution_time_ms": 30,
        }


SKILL_EXECUTORS = {
    "web_search": execute_web_search,
    "calculator": execute_calculator,
    "code_exec": execute_code,
}


@router.get("", response_model=List[SkillResponse])
async def list_skills():
    """List all skills."""
    return [
        SkillResponse(
            id=skill["id"],
            name=skill["name"],
            description=skill["description"],
            enabled=skill["enabled"],
            config=skill["config"],
            usage_count=skill["usage_count"],
            last_used=datetime.fromisoformat(skill["last_used"]) if skill["last_used"] else None,
            created_at=datetime.fromisoformat(skill["created_at"]),
        )
        for skill in SKILLS.values()
    ]


@router.post("", response_model=SkillResponse)
async def create_skill(request: SkillCreate):
    """Create a new skill."""
    skill_id = f"skill_{request.name}"

    if skill_id in SKILLS:
        raise HTTPException(status_code=400, detail="Skill already exists")

    skill = {
        "id": skill_id,
        "name": request.name,
        "description": request.description,
        "enabled": request.enabled,
        "config": request.config,
        "created_at": datetime.utcnow().isoformat(),
        "usage_count": 0,
        "last_used": None,
    }

    SKILLS[skill_id] = skill

    return SkillResponse(
        id=skill["id"],
        name=skill["name"],
        description=skill["description"],
        enabled=skill["enabled"],
        config=skill["config"],
        usage_count=0,
        last_used=None,
        created_at=datetime.fromisoformat(skill["created_at"]),
    )


@router.get("/{skill_name}", response_model=SkillResponse)
async def get_skill(skill_name: str):
    """Get a specific skill."""
    skill_id = f"skill_{skill_name}"

    if skill_id not in SKILLS:
        raise HTTPException(status_code=404, detail="Skill not found")

    skill = SKILLS[skill_id]

    return SkillResponse(
        id=skill["id"],
        name=skill["name"],
        description=skill["description"],
        enabled=skill["enabled"],
        config=skill["config"],
        usage_count=skill["usage_count"],
        last_used=datetime.fromisoformat(skill["last_used"]) if skill["last_used"] else None,
        created_at=datetime.fromisoformat(skill["created_at"]),
    )


@router.patch("/{skill_name}", response_model=SkillResponse)
async def update_skill(skill_name: str, request: SkillUpdate):
    """Update a skill."""
    skill_id = f"skill_{skill_name}"

    if skill_id not in SKILLS:
        raise HTTPException(status_code=404, detail="Skill not found")

    skill = SKILLS[skill_id]

    if request.description is not None:
        skill["description"] = request.description
    if request.enabled is not None:
        skill["enabled"] = request.enabled
    if request.config is not None:
        skill["config"] = request.config

    return SkillResponse(
        id=skill["id"],
        name=skill["name"],
        description=skill["description"],
        enabled=skill["enabled"],
        config=skill["config"],
        usage_count=skill["usage_count"],
        last_used=datetime.fromisoformat(skill["last_used"]) if skill["last_used"] else None,
        created_at=datetime.fromisoformat(skill["created_at"]),
    )


@router.delete("/{skill_name}")
async def delete_skill(skill_name: str):
    """Delete a skill."""
    skill_id = f"skill_{skill_name}"

    if skill_id not in SKILLS:
        raise HTTPException(status_code=404, detail="Skill not found")

    del SKILLS[skill_id]

    return {"status": "deleted", "skill": skill_name}


@router.post("/execute", response_model=SkillExecutionResponse)
async def execute_skill(request: SkillExecutionRequest):
    """Execute a skill."""
    skill_id = f"skill_{request.skill}"

    if skill_id not in SKILLS:
        raise HTTPException(status_code=404, detail="Skill not found")

    skill = SKILLS[skill_id]

    if not skill["enabled"]:
        raise HTTPException(status_code=400, detail="Skill is disabled")

    log_id = str(uuid.uuid4())
    start_time = time.time()

    try:
        executor = SKILL_EXECUTORS.get(request.skill)
        if executor:
            result = await executor(request.params)
        else:
            result = {"message": f"Skill '{request.skill}' executed successfully"}

        execution_time = int((time.time() - start_time) * 1000)

        skill["usage_count"] += 1
        skill["last_used"] = datetime.utcnow().isoformat()

        log = {
            "id": log_id,
            "skill_id": skill_id,
            "skill_name": skill["name"],
            "params": request.params,
            "result": result,
            "status": SkillStatus.SUCCESS.value,
            "execution_time_ms": execution_time,
            "created_at": datetime.utcnow().isoformat(),
        }
        SKILL_LOGS.append(log)

        return SkillExecutionResponse(
            id=log_id,
            skill=request.skill,
            params=request.params,
            result=result,
            status=SkillStatus.SUCCESS,
            execution_time_ms=execution_time,
        )

    except Exception as e:
        execution_time = int((time.time() - start_time) * 1000)

        log = {
            "id": log_id,
            "skill_id": skill_id,
            "skill_name": skill["name"],
            "params": request.params,
            "result": None,
            "status": SkillStatus.ERROR.value,
            "error_message": str(e),
            "execution_time_ms": execution_time,
            "created_at": datetime.utcnow().isoformat(),
        }
        SKILL_LOGS.append(log)

        return SkillExecutionResponse(
            id=log_id,
            skill=request.skill,
            params=request.params,
            status=SkillStatus.ERROR,
            error_message=str(e),
            execution_time_ms=execution_time,
        )


@router.get("/logs/recent", response_model=List[SkillLogResponse])
async def get_skill_logs(limit: int = 50):
    """Get recent skill execution logs."""
    logs = SKILL_LOGS[-limit:][::-1]

    return [
        SkillLogResponse(
            id=log["id"],
            skill_id=log["skill_id"],
            skill_name=log["skill_name"],
            params=log["params"],
            result=log.get("result"),
            status=SkillStatus(log["status"]),
            execution_time_ms=log.get("execution_time_ms"),
            created_at=datetime.fromisoformat(log["created_at"]),
        )
        for log in logs
    ]
