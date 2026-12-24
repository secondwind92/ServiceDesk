import os
import hashlib, hmac, time
from threading import Lock
from collections import OrderedDict
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Literal
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from argon2 import PasswordHasher
import jwt, secrets
from datetime import timedelta
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, String, Text, DateTime, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

from sqlalchemy.engine import URL
engine = create_engine(os.environ.get('DATABASE_URL') or URL.create('postgresql+psycopg',username='desk',password=os.environ['POSTGRES_PASSWORD'],host='db',database='servicedesk'), pool_pre_ping=True)
class Base(DeclarativeBase): pass
class Ticket(Base):
    __tablename__ = 'tickets'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    kind: Mapped[str] = mapped_column(String(30))
    priority: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(30), default='Open')
    assignee: Mapped[str] = mapped_column(String(100), default='Unassigned')
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    role: Mapped[str] = mapped_column(String(20))
class Note(Base):
    __tablename__ = 'notes'
    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int]
    author: Mapped[str] = mapped_column(String(80))
    body: Mapped[str] = mapped_column(Text)
    internal: Mapped[bool]
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
ph=PasswordHasher()
secret=os.environ['JWT_SECRET']
if len(secret)<32: raise RuntimeError('JWT_SECRET must have at least 32 characters')
def credential_stamp(u):
    return hmac.new(secret.encode(),u.password_hash.encode(),hashlib.sha256).hexdigest()
_attempts=OrderedDict()
_attempt_lock=Lock()
def limit_login(ip):
    now=time.monotonic()
    with _attempt_lock:
        while _attempts and next(iter(_attempts.values()))[0] <= now-60:
            _attempts.popitem(last=False)
        start,count=_attempts.get(ip,(now,0))
        if count>=10: raise HTTPException(429,'Too many login attempts; try again in one minute',headers={'Retry-After':'60'})
        if ip not in _attempts and len(_attempts)>=10000: raise HTTPException(429,'Login temporarily busy')
        _attempts[ip]=(start,count+1)

bearer=HTTPBearer(auto_error=False)
def current(c: HTTPAuthorizationCredentials=Depends(bearer)):
    try:
        claims=jwt.decode(c.credentials,secret,algorithms=['HS256'],options={'require':['sub','exp','ver']})
        name=claims['sub']
        with Session(engine) as s:
            u=s.scalar(select(User).where(User.username==name))
            if u and hmac.compare_digest(credential_stamp(u),claims['ver']): return u
    except Exception: pass
    raise HTTPException(401,'Sign in required')
def staff(u=Depends(current)):
    if u.role not in ('admin','technician'): raise HTTPException(403,'Staff only')
    return u
def admin(u=Depends(current)):
    if u.role!='admin': raise HTTPException(403,'Administrator only')
    return u
class Login(BaseModel):
    username: str = Field(min_length=1,max_length=80)
    password: str = Field(min_length=1,max_length=256)
class NewUser(Login):
    role: Literal['admin','technician','employee']
class NewNote(BaseModel):
    body: str = Field(min_length=1,max_length=10000)
    internal: bool=False
class NewTicket(BaseModel):
    title: str = Field(min_length=1,max_length=200)
    description: str = Field(max_length=10000)
    kind: Literal['Incident','Service request']
    priority: Literal['Low','Medium','High','Critical']
class UpdateTicket(BaseModel):
    status: Literal['Open','In progress','Resolved']
    assignee: str = Field(min_length=1,max_length=100)
@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        if not s.scalar(select(User).where(User.role=='admin')):
            password=os.environ.get('ADMIN_PASSWORD')
            if not password or len(password)<12: raise RuntimeError('Set ADMIN_PASSWORD (12+ characters)')
            s.add(User(username='admin',password_hash=ph.hash(password),role='admin')); s.commit()
    yield
app = FastAPI(title='ServiceDesk', lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=[x.strip() for x in os.getenv('CORS_ORIGINS','http://localhost:3000,http://127.0.0.1:3000').split(',') if x.strip()],allow_methods=['*'],allow_headers=['*'])
def serialize(t):
    return {k:getattr(t,k) for k in ('id','title','description','kind','priority','status','assignee','created')}
@app.get('/tickets')
def tickets(u=Depends(staff)):
    with Session(engine) as s: return [serialize(t) for t in s.scalars(select(Ticket).order_by(Ticket.id.desc()))]
@app.post('/tickets',status_code=201)
def create(data:NewTicket,u=Depends(current)):
    with Session(engine) as s:
        t=Ticket(**data.model_dump()); s.add(t); s.commit(); s.refresh(t); return serialize(t)
@app.patch('/tickets/{id}')
def update(id:int,data:UpdateTicket,u=Depends(staff)):
    with Session(engine) as s:
        t=s.get(Ticket,id)
        if not t: raise HTTPException(404,'Ticket not found')
        s.add(Note(ticket_id=id,author=u.username,body=f"Status: {t.status} → {data.status}; assignee: {t.assignee} → {data.assignee}",internal=True)); t.status=data.status; t.assignee=data.assignee; s.commit(); s.refresh(t); return serialize(t)

@app.post('/login')
def login(data:Login, request:Request):
    limit_login(request.client.host if request.client else "unknown")
    with Session(engine) as s:
        u=s.scalar(select(User).where(User.username==data.username))
        try:
            if not u or not ph.verify(u.password_hash,data.password): raise ValueError()
        except Exception: raise HTTPException(401,'Invalid credentials')
        return {'token':jwt.encode({'sub':u.username,'ver':credential_stamp(u),'exp':datetime.now(timezone.utc)+timedelta(hours=8)},secret,algorithm='HS256'),'username':u.username,'role':u.role}
@app.get('/users')
def users(u=Depends(admin)):
    with Session(engine) as s: return [{'username':x.username,'role':x.role} for x in s.scalars(select(User))]
@app.post('/users')
def add_user(data:NewUser,u=Depends(admin)):
    if len(data.password)<12: raise HTTPException(400,'Password must have 12 characters')
    with Session(engine) as s:
        if s.scalar(select(User).where(User.username==data.username)): raise HTTPException(409,'Username exists')
        s.add(User(username=data.username,password_hash=ph.hash(data.password),role=data.role));s.commit();return {'ok':True}
@app.get('/tickets/{id}/notes')
def notes(id:int,u=Depends(staff)):
    with Session(engine) as s: return [{'author':n.author,'body':n.body,'internal':n.internal,'created':n.created} for n in s.scalars(select(Note).where(Note.ticket_id==id).order_by(Note.id))]
@app.post('/tickets/{id}/notes')
def add_note(id:int,data:NewNote,u=Depends(staff)):
    with Session(engine) as s:
        if not s.get(Ticket,id): raise HTTPException(404,'Ticket not found')
        s.add(Note(ticket_id=id,author=u.username,**data.model_dump()));s.commit();return {'ok':True}

# Additive tables: existing tickets and accounts remain unchanged.
class Asset(Base):
    __tablename__='assets'
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(200))
    category: Mapped[str]=mapped_column(String(80))
    owner: Mapped[str]=mapped_column(String(100))
class Article(Base):
    __tablename__='articles'
    id: Mapped[int]=mapped_column(primary_key=True)
    title: Mapped[str]=mapped_column(String(200))
    body: Mapped[str]=mapped_column(Text)
class AssetInput(BaseModel):
    name:str=Field(min_length=1,max_length=200)
    category:str=Field(min_length=1,max_length=80)
    owner:str=Field(max_length=100)
class ArticleInput(BaseModel):
    title:str=Field(min_length=1,max_length=200)
    body:str=Field(min_length=1,max_length=10000)
@app.get('/assets')
def assets(u=Depends(staff)):
    with Session(engine) as s: return [{'id':x.id,'name':x.name,'category':x.category,'owner':x.owner} for x in s.scalars(select(Asset))]
@app.post('/assets',status_code=201)
def asset_create(data:AssetInput,u=Depends(staff)):
    with Session(engine) as s: s.add(Asset(**data.model_dump()));s.commit();return {'ok':True}
@app.get('/articles')
def articles(u=Depends(current)):
    with Session(engine) as s: return [{'id':x.id,'title':x.title,'body':x.body} for x in s.scalars(select(Article))]
@app.post('/articles',status_code=201)
def article_create(data:ArticleInput,u=Depends(staff)):
    with Session(engine) as s: s.add(Article(**data.model_dump()));s.commit();return {'ok':True}
@app.get('/overview')
def overview(u=Depends(staff)):
    with Session(engine) as s:
        rows=list(s.scalars(select(Ticket)))
        now=datetime.now(timezone.utc)
        targets=policy_values(s)
        overdue=[{'id':t.id,'title':t.title,'priority':t.priority,'due':t.created+timedelta(hours=targets.get(t.priority,72))} for t in rows if t.status!='Resolved' and now>t.created+timedelta(hours=targets.get(t.priority,72))]
        return {'total':len(rows),'status':{k:sum(t.status==k for t in rows) for k in ['Open','In progress','Resolved']},'priority':{k:sum(t.priority==k for t in rows) for k in targets},'overdue':overdue,'targets':targets}

@app.put('/assets/{id}')
def asset_edit(id:int,data:AssetInput,u=Depends(staff)):
    with Session(engine) as s:
        x=s.get(Asset,id)
        if not x: raise HTTPException(404,'Asset not found')
        for k,v in data.model_dump().items(): setattr(x,k,v)
        s.commit();return {'ok':True}
@app.put('/articles/{id}')
def article_edit(id:int,data:ArticleInput,u=Depends(staff)):
    with Session(engine) as s:
        x=s.get(Article,id)
        if not x: raise HTTPException(404,'Article not found')
        for k,v in data.model_dump().items(): setattr(x,k,v)
        s.commit();return {'ok':True}

@app.get('/reports')
def reports(u=Depends(staff)):
    with Session(engine) as s:
        rows=list(s.scalars(select(Ticket).order_by(Ticket.id.desc())))
        return [serialize(t) for t in rows]

class DemoRun(Base):
    __tablename__='demo_runs'
    id: Mapped[int]=mapped_column(primary_key=True)
@app.post('/demo')
def demo(u=Depends(admin)):
    with Session(engine) as s:
        if s.get(DemoRun,1): raise HTTPException(409,'Demo already generated')
        s.add(DemoRun(id=1))
        for i in range(150):
            s.add(Ticket(title=f'DEMO {i+1}: '+['VPN access','Printer offline','Software request','Password reset','Workstation issue'][i%5],description='Fictional training record',kind=['Incident','Service request'][i%2],priority=['Low','Medium','High','Critical'][i%4],status=['Open','In progress','Resolved'][i%3],created=datetime.now(timezone.utc)-timedelta(hours=i*3)))
        for i in range(100): s.add(Asset(name=f'DEMO-ASSET-{i+1:03}',category=['Laptop','Monitor','Printer','Server'][i%4],owner='Unassigned'))
        for i in range(25): s.add(Article(title=f'DEMO guide {i+1}: '+['VPN','Printing','Account access','Network','Software'][i%5],body='Verify the reported issue, collect error details, consult approved procedures, and document the outcome. Fictional training article.'))
        s.commit();return {'ok':True}

class WorkItem(Base):
    __tablename__='work_items'
    id: Mapped[int]=mapped_column(primary_key=True)
    kind: Mapped[str]=mapped_column(String(20))
    title: Mapped[str]=mapped_column(String(200))
    description: Mapped[str]=mapped_column(Text)
    status: Mapped[str]=mapped_column(String(30))
    author: Mapped[str]=mapped_column(String(80))
class WorkInput(BaseModel):
    kind: Literal['Problem','Change','Department']
    title: str=Field(min_length=1,max_length=200)
    description: str=Field(max_length=10000)
    status: Literal['Open','In progress','Resolved']='Open'
@app.get('/work')
def work(u=Depends(staff)):
    with Session(engine) as s:
        return [{k:getattr(x,k) for k in ('id','kind','title','description','status','author')} for x in s.scalars(select(WorkItem).order_by(WorkItem.id.desc()))]
@app.post('/work',status_code=201)
def work_create(data:WorkInput,u=Depends(staff)):
    if data.kind=='Department' and u.role!='admin': raise HTTPException(403,'Administrator only')
    with Session(engine) as s:
        s.add(WorkItem(**data.model_dump(),author=u.username));s.commit();return {'ok':True}
@app.put('/work/{id}')
def work_update(id:int,data:WorkInput,u=Depends(staff)):
    with Session(engine) as s:
        x=s.get(WorkItem,id)
        if not x: raise HTTPException(404,'Not found')
        if 'Department' in (x.kind,data.kind) and u.role!='admin': raise HTTPException(403,'Administrator only')
        for k,v in data.model_dump().items(): setattr(x,k,v)
        s.commit();return {'ok':True}
@app.get('/health')
def health():
    from sqlalchemy import text
    with engine.connect() as c: c.execute(text('SELECT 1'))
    return {'status':'ok'}
@app.get('/analytics')
def analytics(u=Depends(staff)):
    with Session(engine) as s:
        rows=list(s.scalars(select(Ticket)))
        groups={}
        for t in rows:
            g=groups.setdefault(t.assignee,{'total':0,'resolved':0});g['total']+=1;g['resolved']+=int(t.status=='Resolved')
        return {'technicians':groups,'recent':[serialize(t) for t in sorted(rows,key=lambda t:t.id,reverse=True)[:10]]}
class PasswordChange(BaseModel):
    old_password:str=Field(max_length=256)
    new_password:str=Field(min_length=12,max_length=256)
@app.post('/profile/password')
def password_change(data:PasswordChange,u=Depends(current)):
    with Session(engine) as s:
        x=s.get(User,u.id)
        try: ph.verify(x.password_hash,data.old_password)
        except Exception: raise HTTPException(400,'Incorrect current password')
        x.password_hash=ph.hash(data.new_password);s.commit();return {'ok':True}

class Policy(Base):
    __tablename__='sla_policies'
    priority: Mapped[str]=mapped_column(String(20),primary_key=True)
    hours: Mapped[int]
class PolicyInput(BaseModel):
    hours:int=Field(ge=1,le=8760)
def policy_values(s):
    result={'Critical':4,'High':8,'Medium':24,'Low':72}
    result.update({p.priority:p.hours for p in s.scalars(select(Policy))})
    return result
@app.get('/sla/policies')
def get_policies(u=Depends(staff)):
    with Session(engine) as s:return policy_values(s)
@app.put('/sla/policies/{priority}')
def set_policy(priority:Literal['Critical','High','Medium','Low'],data:PolicyInput,u=Depends(admin)):
    with Session(engine) as s:
        s.merge(Policy(priority=priority,hours=data.hours));s.commit();return policy_values(s)
@app.get('/notifications')
def notifications(u=Depends(staff)):
    with Session(engine) as s:
        targets=policy_values(s);now=datetime.now(timezone.utc)
        return [{'id':t.id,'title':t.title,'priority':t.priority} for t in s.scalars(select(Ticket)) if t.status!='Resolved' and now>t.created+timedelta(hours=targets.get(t.priority,72)) and (u.role=='admin' or t.assignee==u.username)]
