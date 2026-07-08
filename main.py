from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/document_db"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    subject = Column(String(100), nullable=False)
    document_type = Column(String(50), nullable=False)
    file_url = Column(String(255), nullable=False)


Base.metadata.create_all(bind=engine)


class DocumentCreate(BaseModel):
    title: str
    subject: str
    document_type: str
    file_url: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app = FastAPI()


@app.get("/documents")
def get_documents(db: Session = Depends(get_db)):
    documents = db.query(Document).all()

    return {
        "message": "Lấy danh sách tài liệu thành công",
        "data": documents
    }


@app.post("/documents")
def create_document(document: DocumentCreate, db: Session = Depends(get_db)):
    new_document = Document(
        title=document.title,
        subject=document.subject,
        document_type=document.document_type,
        file_url=document.file_url
    )

    db.add(new_document)
    db.commit()
    db.refresh(new_document)

    return {
        "message": "Thêm tài liệu thành công",
        "data": new_document
    }


@app.delete("/documents/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.id == document_id).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Tài liệu không tồn tại"
        )

    db.delete(document)
    db.commit()

    return {
        "message": "Xóa tài liệu thành công",
        "data": {
            "id": document.id,
            "title": document.title,
            "subject": document.subject
        }
    }
