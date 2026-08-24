"""
main.py
=======
Projeto 2 do portfólio: API REST para acompanhar treinos.

O QUE É UMA API REST (rápido resumo):
É um programa que fica "escutando" pedidos via HTTP (os mesmos verbos
que o navegador usa) e responde com dados em JSON. Cada combinação de
verbo HTTP + caminho (endpoint) representa uma ação:

  GET    /treinos          -> listar todos os treinos
  GET    /treinos/{id}     -> ver um treino específico
  POST   /treinos          -> criar um novo treino
  PATCH  /treinos/{id}     -> atualizar um treino (ex: marcar como feito)
  DELETE /treinos/{id}     -> apagar um treino
  GET    /treinos/resumo   -> estatísticas (total de treinos, por grupo muscular)

COMO RODAR:
    pip install -r requirements.txt
    uvicorn main:app --reload

Depois, abra no navegador:
    http://127.0.0.1:8000/docs
Isso mostra uma interface interativa (gerada automaticamente pelo
FastAPI) onde dá pra testar cada endpoint sem escrever nenhum código
de cliente.
"""

from collections import Counter
from typing import List

from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Session, select

from database import criar_banco_e_tabelas, obter_sessao
from models import Treino, TreinoAtualizar, TreinoCriar

app = FastAPI(
    title="API de Treinos",
    description="Projeto de portfólio: acompanhamento de treinos de academia.",
    version="1.0.0",
)


@app.on_event("startup")
def ao_iniciar():
    criar_banco_e_tabelas()


@app.post("/treinos", response_model=Treino, status_code=201)
def criar_treino(treino: TreinoCriar, sessao: Session = Depends(obter_sessao)):
   
    novo_treino = Treino.model_validate(treino)  # converte TreinoCriar -> Treino
    sessao.add(novo_treino)
    sessao.commit()          # grava no banco de fato
    sessao.refresh(novo_treino)  # recarrega o objeto com o 'id' gerado pelo banco
    return novo_treino


@app.get("/treinos", response_model=List[Treino])
def listar_treinos(
    grupo_muscular: str | None = None,
    concluido: bool | None = None,
    sessao: Session = Depends(obter_sessao),
):
   
    consulta = select(Treino)
    if grupo_muscular:
        consulta = consulta.where(Treino.grupo_muscular == grupo_muscular)
    if concluido is not None:
        consulta = consulta.where(Treino.concluido == concluido)

    return sessao.exec(consulta).all()


@app.get("/treinos/resumo")
def resumo_treinos(sessao: Session = Depends(obter_sessao)):
   
    treinos = sessao.exec(select(Treino)).all()
    total = len(treinos)
    concluidos = sum(1 for t in treinos if t.concluido)
    por_grupo = Counter(t.grupo_muscular for t in treinos)

    return {
        "total_treinos": total,
        "concluidos": concluidos,
        "pendentes": total - concluidos,
        "por_grupo_muscular": dict(por_grupo),
    }


@app.get("/treinos/{treino_id}", response_model=Treino)
def obter_treino(treino_id: int, sessao: Session = Depends(obter_sessao)):
    
    treino = sessao.get(Treino, treino_id)
    if not treino:
        raise HTTPException(status_code=404, detail="Treino não encontrado.")
    return treino


@app.patch("/treinos/{treino_id}", response_model=Treino)
def atualizar_treino(
    treino_id: int, dados: TreinoAtualizar, sessao: Session = Depends(obter_sessao)
):
    
    treino = sessao.get(Treino, treino_id)
    if not treino:
        raise HTTPException(status_code=404, detail="Treino não encontrado.")

    dados_para_atualizar = dados.model_dump(exclude_unset=True)
    for campo, valor in dados_para_atualizar.items():
        setattr(treino, campo, valor)

    sessao.add(treino)
    sessao.commit()
    sessao.refresh(treino)
    return treino


@app.delete("/treinos/{treino_id}", status_code=204)
def apagar_treino(treino_id: int, sessao: Session = Depends(obter_sessao)):
   
    treino = sessao.get(Treino, treino_id)
    if not treino:
        raise HTTPException(status_code=404, detail="Treino não encontrado.")

    sessao.delete(treino)
    sessao.commit()
