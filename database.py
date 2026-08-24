from sqlmodel import SQLModel, Session, create_engine


DATABASE_URL = "sqlite:///treino.db"
engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})


def criar_banco_e_tabelas():

    SQLModel.metadata.create_all(engine)


def obter_sessao():
   
    with Session(engine) as sessao:
        yield sessao
