from fastapi import APIRouter, Response, Request, HTTPException, Depends
from pydantic import BaseModel, Field
from uuid import UUID,  uuid4
from slowapi import Limiter
from slowapi.util import get_remote_address

todo_router =APIRouter (prefix="/todo", tags=["Todo"])

limiter = Limiter(key_func=get_remote_address)

class Todo (BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name :str
    category :str
    status : bool = False

db: list[Todo] =[]

class BaseOut(BaseModel):
    msg:str
    error:str = None


class TodoCreateOut(BaseOut):
    todo: Todo
    api_count: int
@todo_router.post("/create", response_model =TodoCreateOut)
@limiter.limit("2/minute")
def create_todo (request: Request, todo: Todo) -> TodoCreateOut:
    db.append(todo)
    return TodoCreateOut(todo=todo, msg ="Todo Created", api_count= request.app.state.request_count,)

class TodoGetOut(BaseOut):
    todos: list[Todo]

@todo_router.get("/todos")
@limiter.limit("3/minute")
def fetch_todos():
    return TodoGetOut(todos=db, msg="Tdodos fetch")

def check_id(id:str)->UUID:
    try:
        id = UUID(id)
    except Exception as ex:
        raise HTTPException(detail=BaseOut(msg="Wrong UUID", error=str(ex)).model_dump(),
        status_code=400,)
    return id
@todo_router.get("/todo/{id}", response_model = TodoCreateOut | BaseOut)
def fetch_todo (request: Request, id: UUID = Depends(check_id))-> TodoCreateOut | BaseOut:
    for todo in db:
        if todo.id == id:
            return Response(content=TodoCreateOut(todo=todo, msg="Todo Found").model_dump_json(), status_code=200, )
    return Response(content=BaseOut(msg="Todo not found").model_dump_json(), status_code=404,)


@todo_router.put("/update_name/{id}", response_model = TodoCreateOut | BaseOut)
def update_name(todo:Todo, id:UUID = Depends(check_id),)->TodoCreateOut | BaseOut:
    for _todo in db:
        if _todo.id== id:
            _todo.name = todo.name
            return TodoCreateOut(todo=_todo, msg="Todo Updated")
    return BaseOut(msg="Todo with UUID is not available")


@todo_router.delete("/delete/{id}", response_model = BaseOut)
def delete_todo(id:UUID = Depends(check_id)) -> BaseOut:
    for i, todo in enumerate[Todo](db):
        if todo.id== id:
            del db[i]
            return BaseOut(msg = "Todo deleted")
    return BaseOut(msg= "Todo with UUID is not available")
@todo_router.get("/category", response_model= TodoGetOut | BaseOut)
def fetch_todos_by_category(category:str)-> TodoGetOut | BaseOut:
    todos: list[Todo] = []
    for todo in db:
        if todo.category == category:
            todos.append(todo)

    if not todos:
        return BaseOut(msg="Todo with given category is not available.")

    return TodoGetOut(todos=todos, msg="Todos found.")
