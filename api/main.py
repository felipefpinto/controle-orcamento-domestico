from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import List
from datetime import date
import os

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://postgres:postgres@db:5432/finance")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class TransacaoDB(Base):
    __tablename__ = "transacoes"
    id = Column(Integer, primary_key=True, index=True)
    data = Column(Date)
    descricao = Column(String)
    categoria = Column(String)
    tipo = Column(String)
    valor = Column(Float)

class Transacao(BaseModel):
    id: int
    data: date
    descricao: str
    categoria: str
    tipo: str
    valor: float
    class Config:
        orm_mode = True

class TransacaoCreate(BaseModel):
    data: date
    descricao: str
    categoria: str
    tipo: str
    valor: float

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

app = FastAPI(title="API de Gerenciamento Financeiro")

@app.get("/transacoes", response_model=List[Transacao])
def listar_transacoes(db: Session = Depends(get_db)):
    return db.query(TransacaoDB).order_by(TransacaoDB.data.desc()).all()

@app.get("/transacoes/resumo")
def resumo_financeiro(db: Session = Depends(get_db)):
    total_entradas = db.query(func.sum(TransacaoDB.valor)).filter(TransacaoDB.tipo == "entrada").scalar() or 0
    total_saidas = db.query(func.sum(TransacaoDB.valor)).filter(TransacaoDB.tipo == "saida").scalar() or 0
    saldo = total_entradas - total_saidas
    return {"entradas": total_entradas, "saidas": total_saidas, "saldo": saldo}

@app.post("/transacoes", response_model=Transacao)
def criar_transacao(transacao: TransacaoCreate, db: Session = Depends(get_db)):
    nova = TransacaoDB(**transacao.dict())
    db.add(nova)
    db.commit()
    db.refresh(nova)
    return nova

@app.put("/transacoes/{transacao_id}", response_model=Transacao)
def atualizar_transacao(transacao_id: int, transacao: TransacaoCreate, db: Session = Depends(get_db)):
    registro = db.query(TransacaoDB).filter(TransacaoDB.id == transacao_id).first()
    if not registro:
        raise HTTPException(status_code=404, detail="Transação não encontrada")
    for campo, valor in transacao.dict().items():
        setattr(registro, campo, valor)
    db.commit()
    db.refresh(registro)
    return registro


@app.delete("/transacoes/{transacao_id}")
def deletar_transacao(transacao_id: int, db: Session = Depends(get_db)):
    registro = db.query(TransacaoDB).filter(TransacaoDB.id == transacao_id).first()
    if not registro:
        raise HTTPException(status_code=404, detail="Transação não encontrada")
    db.delete(registro)
    db.commit()
    return {"mensagem": "Transação excluída com sucesso"}
