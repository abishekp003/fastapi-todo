from fastapi import FastAPI,Depends,HTTPException

from schemas import Todo as TodoSchema,TodoCreate
from models import Todo as TodoModel
from sqlalchemy.orm import Session
from database import SessionLocal,Base,engine
Base.metadata.create_all(bind=engine)

app=FastAPI()

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()    

# Create a simple route
@app.post("/todos", response_model=TodoSchema)
def create(todo: TodoCreate,db: Session=Depends(get_db)):
    db_todo=TodoModel(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

@app.get("/todos",response_model=list[TodoSchema])
def read_todos(db: Session=Depends(get_db)):
    return db.query(TodoModel).all()

@app.get("/todos/{todo_id}",response_model=TodoSchema)
def read_todo(todo_id:int,db: Session=Depends(get_db)):
    todo=db.query(TodoModel).filter(TodoModel.id==todo_id).first()
    if not todo:
        raise HTTPException(status_code=404,detail="todo not found")
    return todo

@app.put("/todos/{todo_id}",response_model=TodoSchema)
def update_todo(todo_id:int,updated:TodoCreate,db: Session=Depends(get_db)):
    todo=db.query(TodoModel).filter(TodoModel.id==todo_id).first()
    if not todo:
            raise HTTPException(status_code=404,detail="todo not found")
    for key,value in updated.dict().items():
        setattr(todo,key,value)  
    db.commit()     
    db.refresh(todo) 
    return todo

@app.delete("/todos/{todo_id}")
def delete_todo(todo_id:int,db: Session=Depends(get_db)):
    todo=db.query(TodoModel).filter(TodoModel.id==todo_id).first()
    if not todo:
        raise HTTPException(status_code=404,detail="todo not found")
    db.delete(todo)
    db.commit()
    return {"message":"todo delete successfully"}    

