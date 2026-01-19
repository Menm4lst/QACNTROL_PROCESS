"""
Script para inicializar la base de datos y crear el usuario administrador por defecto.

Uso:
    python init_db.py
"""
from app.database import engine, Base, SessionLocal
from app.services import auth_service

def init_database():
    """Inicializar base de datos"""
    print("Creando tablas...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tablas creadas")
    
    db = SessionLocal()
    try:
        print("Creando usuario administrador...")
        auth_service.create_default_admin(db)
        print("✅ Usuario administrador creado")
    finally:
        db.close()
    
    print("\n🎉 Base de datos inicializada correctamente")
    print("\nPuedes iniciar la aplicación con:")
    print("    python main.py")

if __name__ == "__main__":
    init_database()
