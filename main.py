# Это задания с innoprog, просто разбирался --------------------------------------------------------

from sqlalchemy import create_engine, text, Column, Integer, String, desc
from sqlalchemy.orm import declarative_base, Session

engine = create_engine('postgresql+psycopg2://admin:2584@localhost:5432/workshop_db')
conn = engine.connect()

Base = declarative_base()


class TempTable(Base):
    __tablename__ = 'temp_table'
    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)
    text = Column(String(250))


Base.metadata.create_all(engine)


with Session(engine) as session:
    req = TempTable(text='jtrerejerjrej')
    session.add(req)
    session.commit()

# ---------------------------------------------------------------------------------------

# Это тоже с innoprog -------------------------------------------------------------------

from sqlalchemy import func, select, create_engine

engine = create_engine('postgresql+psycopg2://admin:2584@localhost:5432/workshop_db')

with engine.connect() as conn:
    q = select(
        TempTable.text,
        func.sum(TempTable.id).label('sum_id')
    ).group_by(TempTable.text).order_by(desc('sum_id'))
    r = conn.execute(q)
    print(*r.fetchall(), sep='\n')

# ---------------------------------------------------------------------------------------

# Это когда то пытался разобраться, как в FastAPI собрать современное веб-приложение.
# Нейронка сказала что в продакшене нужно использовать асинхронный engine
# (Сейчас я уже не помню что тут что)

# config - это файл в проекте был, где был класс Settings(BaseSettings).

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from config import settings
from collections.abc import AsyncGenerator

engine = create_async_engine(url=settings.database_url)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db() -> AsyncGenerator:
    async with SessionLocal() as session:
        yield session

# Это делал модели с асинхронным engine

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(String(100))
    password: Mapped[str] = mapped_column(String(100))

    tasks: Mapped[list["Task"]] = relationship(back_populates="owner")


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    desc: Mapped[str] = mapped_column(String(200))
    priority: Mapped[str] = mapped_column(String(50))

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=True)

    owner: Mapped["User"] = relationship(back_populates="tasks")


# ---------------------------------------------------------------------------------------

# Это тоже давно делал проект, но уже с синхронным engine
# Тут мне более всё понятно

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import sessionmaker, DeclarativeBase, relationship
import os
from dotenv import load_dotenv
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr

load_dotenv()

SQLALCHEMY_URL_DATABASE = os.getenv('SQLALCHEMY_URL_DATABASE') 
engine = create_engine(SQLALCHEMY_URL_DATABASE)
SessionLocal = sessionmaker(autoflush=False, bind=engine)


# Database


class Base(DeclarativeBase):
    pass


class Users(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    avatar = Column(String, nullable=True)
    login = Column(String)
    email = Column(String)
    password = Column(String)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)
    status_id = Column(Integer, ForeignKey('statuses.id'), default=1)

    status = relationship('Statuses', back_populates='user')
    user_project = relationship('Users_Projects', back_populates='user')
    task = relationship('Tasks', back_populates='user')
    taskcomment = relationship('TaskComments', back_populates='user')


class Projects(Base):
    __tablename__ = 'projects'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(String, nullable=True)
    status_id = Column(Integer, ForeignKey('statuses.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)

    status = relationship('Statuses', back_populates='project')
    user_project = relationship('Users_Projects', back_populates='project')
    task = relationship('Tasks', back_populates='project')


class Tasks(Base):
    __tablename__ = 'tasks'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(String, nullable=True)
    status_id = Column(Integer, ForeignKey('statuses.id'), default=1)
    priority_id = Column(Integer, ForeignKey('priorities.id'))
    deadline = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = Column(Integer, ForeignKey('users.id'))
    project_id = Column(Integer, ForeignKey('projects.id'))

    status = relationship('Statuses', back_populates='task')
    priority = relationship('Priorities', back_populates='task')
    user = relationship('Users', back_populates='task')
    project = relationship('Projects', back_populates='task')
    taskcomment = relationship('TaskComments', back_populates='task')


class TaskComments(Base):
    __tablename__ = 'taskcomments'

    id = Column(Integer, primary_key=True, index=True)
    text = Column(String)
    task_id = Column(Integer, ForeignKey('tasks.id'))
    user_id = Column(Integer, ForeignKey('users.id'))

    task = relationship('Tasks', back_populates='taskcomment')
    user = relationship('Users', back_populates='taskcomment')

class Users_Projects(Base):
    __tablename__ = 'users_projects'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    project_id = Column(Integer, ForeignKey('projects.id'))

    user = relationship('Users', back_populates='user_project')
    project = relationship('Projects', back_populates='user_project')


class Statuses(Base):
    __tablename__ = 'statuses'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(String, nullable=True)

    user = relationship('Users', back_populates='status')
    project = relationship('Projects', back_populates='status')
    task = relationship('Tasks', back_populates='status')


class Priorities(Base):
    __tablename__ = 'priorities'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(String, nullable=True)

    task = relationship('Tasks', back_populates='priority')


# Pydantic


class UserSchema(BaseModel):
    login : str = Field(min_length=3, max_length=30)
    email : EmailStr
    password : str = Field(min_length=3)
    password2 : str = Field(min_length=3)


class LoginSchema(BaseModel):
    login : str = Field(min_length=3, max_length=30)
    password : str = Field(min_length=3)


class EditProfileSchema(BaseModel):
    login : str = Field(min_length=3, max_length=30)
    email : EmailStr
    new_password : str | None = Field(None, min_length=3)
    new_password2 : str | None = Field(None, min_length=3)
    current_password : str | None = Field(None, min_length=3)
    avatar : str | None = None


class CreateProjectSchema(BaseModel):
    name : str = Field(min_length=3, max_length=150)
    description : str | None = Field(None, min_length=3, max_length=255)
    status_id : int


class CreateTaskSchema(BaseModel):
    title : str = Field(min_length=3, max_length=50)
    description : str | None = Field(None, min_length=3, max_length=255)
    assignee_id : int
    deadline : datetime
    priority : int


class CreateComment(BaseModel):
    text : str = Field(max_length=150)


