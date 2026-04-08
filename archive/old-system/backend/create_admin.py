import bcrypt
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User

DATABASE_URL = 'sqlite:///./hr_system.db'
engine = create_engine(DATABASE_URL, connect_args={'check_same_thread': False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

db = SessionLocal()
try:
    admin_user = db.query(User).filter(User.username == 'admin').first()
    if not admin_user:
        hashed_password = bcrypt.hashpw(b'admin123', bcrypt.gensalt())
        admin_user = User(
            username='admin',
            password=hashed_password.decode('utf-8'),
            role='admin'
        )
        db.add(admin_user)
        db.commit()
        print('管理员账号创建成功: admin / admin123')
        print(f'密码哈希: {hashed_password.decode("utf-8")}')
    else:
        print('管理员账号已存在')
        print(f'密码哈希: {admin_user.password}')
except Exception as e:
    print(f'错误: {e}')
    db.rollback()
finally:
    db.close()
