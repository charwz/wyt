# FastAPI 后端
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel, field_serializer
from datetime import date, datetime, timedelta
from typing import List, Optional
import jwt
from passlib.context import CryptContext

from models import Base, Employee, Salary, Attendance, SocialInsurance, HousingFund, User
import openpyxl

# JWT 配置
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# 密码加密
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 密码Bearer
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")

# 数据库
DATABASE_URL = "sqlite:///./hr_system.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建表
Base.metadata.create_all(bind=engine)

# 初始化默认管理员账号
db = SessionLocal()
try:
    # 检查是否已有管理员账号
    admin_user = db.query(User).filter(User.username == "admin").first()
    if not admin_user:
        # 创建默认管理员账号，使用加密密码
        hashed_password = pwd_context.hash("admin123")
        admin_user = User(
            username="admin",
            password=hashed_password,
            role="admin"
        )
        db.add(admin_user)
        db.commit()
        print("默认管理员账号创建成功: admin / admin123")
except Exception as e:
    print(f"初始化管理员账号时出错: {e}")
    db.rollback()
finally:
    db.close()

app = FastAPI(title="HR薪资管理系统")

# CORS 跨域配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000", "http://localhost:8080", "http://127.0.0.1:8080", "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

# 依赖
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 辅助函数
def process_employee_data(data):
    """处理员工数据，包括日期转换和空字符串处理"""
    for key, value in data.items():
        if value == '':
            data[key] = None
        elif key in ('entry_date', 'leave_date') and value:
            try:
                data[key] = date.fromisoformat(value)
            except:
                data[key] = None
    return data

def format_employee_response(employee):
    """格式化员工响应，处理日期的 ISO 格式化"""
    return {
        "id": employee.id,
        "name": employee.name,
        "id_card": employee.id_card,
        "contact": employee.contact,
        "dept": employee.dept,
        "company": employee.company,
        "position": employee.position,
        "base_salary": employee.base_salary,
        "allowances": employee.allowances,
        "total_salary": employee.total_salary,
        "entry_date": employee.entry_date.isoformat() if employee.entry_date else None,
        "leave_date": employee.leave_date.isoformat() if employee.leave_date else None,
        "status": employee.status
    }

# JWT 辅助函数
def verify_password(plain_password, hashed_password):
    """验证密码 - 使用 bcrypt 加密验证"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    """获取密码哈希值 - 使用 bcrypt 加密"""
    return pwd_context.hash(password)

def calculate_tax(gross_salary, social_insurance, housing_fund):
    """
    计算个人所得税（基于2024年个税起征点5000元）
    """
    # 起征点
    threshold = 5000
    
    # 应纳税所得额 = 应发工资 - 社保 - 公积金 - 起征点
    taxable_income = gross_salary - social_insurance - housing_fund - threshold
    
    if taxable_income <= 0:
        return 0
    
    # 个税税率表（2024年）
    if taxable_income <= 3000:
        tax = taxable_income * 0.03
    elif taxable_income <= 12000:
        tax = taxable_income * 0.10 - 210
    elif taxable_income <= 25000:
        tax = taxable_income * 0.20 - 1410
    elif taxable_income <= 35000:
        tax = taxable_income * 0.25 - 2660
    elif taxable_income <= 55000:
        tax = taxable_income * 0.30 - 4410
    elif taxable_income <= 80000:
        tax = taxable_income * 0.35 - 7160
    else:
        tax = taxable_income * 0.45 - 15160
    
    return round(tax, 2)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """获取当前用户"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(current_user: User = Depends(get_current_user)):
    """获取当前活跃用户"""
    return current_user

# ====== Pydantic 模型 ======

# 认证相关模型
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class UserCreate(BaseModel):
    username: str
    password: str
    role: Optional[str] = "user"

class UserResponse(BaseModel):
    id: int
    username: str
    role: str
    
    class Config:
        from_attributes = True

class EmployeeCreate(BaseModel):
    name: str
    id_card: Optional[str] = None
    contact: Optional[str] = None
    dept: Optional[str] = None
    company: Optional[str] = None
    position: Optional[str] = None
    base_salary: Optional[float] = 0
    allowances: Optional[float] = 0
    total_salary: Optional[float] = 0
    entry_date: Optional[str] = None
    leave_date: Optional[str] = None
    status: Optional[str] = "在职"

class EmployeeResponse(EmployeeCreate):
    id: int
    
    model_config = {"from_attributes": True}
    
    @field_serializer('entry_date', 'leave_date')
    def serialize_date(self, value):
        if value is None:
            return None
        return value.isoformat()

class SalaryCreate(BaseModel):
    employee_id: int
    year_month: str
    base_salary: float = 0
    post_salary: float = 0
    performance: float = 0
    commission: float = 0
    absence_days: float = 0
    absence_deduction: float = 0
    leave_days: float = 0
    leave_deduction: float = 0
    full_attendance_bonus: float = 0
    allowance: float = 0
    other: float = 0
    social_insurance: float = 0
    housing_fund: float = 0
    tax: float = 0

class SalaryResponse(SalaryCreate):
    id: int
    gross_salary: float
    net_salary: float
    created_at: Optional[datetime] = None
    
    class Config:
        orm_mode = True

# ====== 考勤 Pydantic 模型 ======
class AttendanceCreate(BaseModel):
    employee_id: int
    year_month: str
    late_count: int = 0
    late_minutes: int = 0
    early_leave_count: int = 0
    early_leave_minutes: int = 0
    forgot_card_count: int = 0
    work_days: float = 0
    required_days: float = 21.75
    business_trip_days: float = 0
    absent_days: float = 0
    leave_days: float = 0

class AttendanceResponse(AttendanceCreate):
    id: int
    
    class Config:
        orm_mode = True

# ====== 社保 Pydantic 模型 ======
class SocialInsuranceCreate(BaseModel):
    employee_id: int
    year_month: str
    base: float = 0
    pension_company: float = 0
    medical_company: float = 0
    medical_extra_company: float = 0
    unemployment_company: float = 0
    work_injury_company: float = 0
    company_total: float = 0
    pension_person: float = 0
    medical_person: float = 0
    unemployment_person: float = 0
    person_total: float = 0

class SocialInsuranceResponse(SocialInsuranceCreate):
    id: int
    
    class Config:
        orm_mode = True

# ====== 公积金 Pydantic 模型 ======
class HousingFundCreate(BaseModel):
    employee_id: int
    year_month: str
    base: float = 0
    person: float = 0
    company: float = 0
    total: float = 0

class HousingFundResponse(HousingFundCreate):
    id: int
    
    class Config:
        orm_mode = True

# ====== API 接口 ======

@app.get("/")
def root():
    return {"message": "HR薪资管理系统 API"}

# 认证相关端点
@app.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """用户登录"""
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/users", response_model=UserResponse)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """创建用户"""
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        password=hashed_password,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    """获取当前用户信息"""
    return current_user

# 员工管理
@app.post("/employees")
def create_employee(employee: EmployeeCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    data = process_employee_data(employee.model_dump())
    db_employee = Employee(**data)
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    return format_employee_response(db_employee)

@app.get("/employees")
def list_employees(db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    employees = db.query(Employee).all()
    return [format_employee_response(e) for e in employees]

@app.get("/employees/{employee_id}")
def get_employee(employee_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="员工不存在")
    return format_employee_response(employee)

@app.put("/employees/{employee_id}")
def update_employee(employee_id: int, employee: EmployeeCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    db_employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not db_employee:
        raise HTTPException(status_code=404, detail="员工不存在")
    data = process_employee_data(employee.model_dump())
    for key, value in data.items():
        setattr(db_employee, key, value)
    db.commit()
    return format_employee_response(db_employee)

@app.delete("/employees/{employee_id}")
def delete_employee(employee_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="员工不存在")
    db.delete(employee)
    db.commit()
    return {"message": "删除成功"}

# 薪资管理
@app.post("/salaries", response_model=SalaryResponse)
def create_salary(salary: SalaryCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    # 计算应发工资
    gross = (salary.base_salary + salary.post_salary + salary.performance + salary.commission 
             + salary.full_attendance_bonus + salary.allowance + salary.other 
             - salary.absence_deduction - salary.leave_deduction)
    
    # 自动计算个税（如果用户没有手动输入或输入为0）
    tax = salary.tax if salary.tax > 0 else calculate_tax(gross, salary.social_insurance, salary.housing_fund)
    
    # 计算实发工资
    net = gross - salary.social_insurance - salary.housing_fund - tax
    
    db_salary = Salary(
        **salary.model_dump(),
        gross_salary=gross,
        net_salary=net,
        tax=tax
    )
    db.add(db_salary)
    db.commit()
    db.refresh(db_salary)
    return db_salary

@app.get("/salaries", response_model=List[SalaryResponse])
def list_salaries(year_month: Optional[str] = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    query = db.query(Salary)
    if year_month:
        query = query.filter(Salary.year_month == year_month)
    return query.all()

@app.get("/salaries/{salary_id}", response_model=SalaryResponse)
def get_salary(salary_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    salary = db.query(Salary).filter(Salary.id == salary_id).first()
    if not salary:
        raise HTTPException(status_code=404, detail="薪资记录不存在")
    return salary

@app.put("/salaries/{salary_id}", response_model=SalaryResponse)
def update_salary(salary_id: int, salary: SalaryCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    """更新薪资记录"""
    db_salary = db.query(Salary).filter(Salary.id == salary_id).first()
    if not db_salary:
        raise HTTPException(status_code=404, detail="薪资记录不存在")
    
    # 计算应发工资
    gross = (salary.base_salary + salary.post_salary + salary.performance + salary.commission 
             + salary.full_attendance_bonus + salary.allowance + salary.other 
             - salary.absence_deduction - salary.leave_deduction)
    
    # 自动计算个税（如果用户没有手动输入或输入为0）
    tax = salary.tax if salary.tax > 0 else calculate_tax(gross, salary.social_insurance, salary.housing_fund)
    
    # 计算实发工资
    net = gross - salary.social_insurance - salary.housing_fund - tax
    
    # 更新所有字段
    db_salary.employee_id = salary.employee_id
    db_salary.year_month = salary.year_month
    db_salary.base_salary = salary.base_salary
    db_salary.post_salary = salary.post_salary
    db_salary.performance = salary.performance
    db_salary.commission = salary.commission
    db_salary.full_attendance_bonus = salary.full_attendance_bonus
    db_salary.allowance = salary.allowance
    db_salary.other = salary.other
    db_salary.absence_days = salary.absence_days
    db_salary.absence_deduction = salary.absence_deduction
    db_salary.leave_days = salary.leave_days
    db_salary.leave_deduction = salary.leave_deduction
    db_salary.social_insurance = salary.social_insurance
    db_salary.housing_fund = salary.housing_fund
    db_salary.tax = tax
    db_salary.gross_salary = gross
    db_salary.net_salary = net
    
    db.commit()
    db.refresh(db_salary)
    return db_salary

@app.delete("/salaries/{salary_id}")
def delete_salary(salary_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    """删除薪资记录"""
    salary = db.query(Salary).filter(Salary.id == salary_id).first()
    if not salary:
        raise HTTPException(status_code=404, detail="薪资记录不存在")
    db.delete(salary)
    db.commit()
    return {"message": "删除成功"}

# 薪资汇总
@app.get("/salaries/summary/{year_month}")
def salary_summary(year_month: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    salaries = db.query(Salary).filter(Salary.year_month == year_month).all()
    
    total_base = sum(s.base_salary for s in salaries)
    total_post = sum(s.post_salary for s in salaries)
    total_performance = sum(s.performance for s in salaries)
    total_commission = sum(s.commission for s in salaries)
    total_gross = sum(s.gross_salary for s in salaries)
    total_social = sum(s.social_insurance for s in salaries)
    total_housing = sum(s.housing_fund for s in salaries)
    total_tax = sum(s.tax for s in salaries)
    total_net = sum(s.net_salary for s in salaries)
    
    return {
        "year_month": year_month,
        "count": len(salaries),
        "total_base": total_base,
        "total_post": total_post,
        "total_performance": total_performance,
        "total_commission": total_commission,
        "total_gross": total_gross,
        "total_social": total_social,
        "total_housing": total_housing,
        "total_tax": total_tax,
        "total_net": total_net,
    }

# ====== 考勤管理 API ======

@app.post("/attendances", response_model=AttendanceResponse)
def create_attendance(attendance: AttendanceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    db_attendance = Attendance(**attendance.model_dump())
    db.add(db_attendance)
    db.commit()
    db.refresh(db_attendance)
    
    # 自动更新薪资记录的考勤扣款
    update_salary_from_attendance(db, attendance.employee_id, attendance.year_month)
    
    return db_attendance

@app.get("/attendances")
def list_attendances(year_month: Optional[str] = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    query = db.query(Attendance).join(Employee)
    if year_month:
        query = query.filter(Attendance.year_month == year_month)
    attendances = query.all()
    
    # 转换数据，添加员工姓名和部门信息
    result = []
    for attendance in attendances:
        attendance_dict = {
            "id": attendance.id,
            "employee_id": attendance.employee_id,
            "employee_name": attendance.employee.name if attendance.employee else "",
            "dept": attendance.employee.dept if attendance.employee else "",
            "year_month": attendance.year_month,
            "late_count": attendance.late_count,
            "late_minutes": attendance.late_minutes,
            "early_leave_count": attendance.early_leave_count,
            "early_leave_minutes": attendance.early_leave_minutes,
            "forgot_card_count": attendance.forgot_card_count,
            "work_days": attendance.work_days,
            "required_days": attendance.required_days,
            "business_trip_days": attendance.business_trip_days,
            "absent_days": attendance.absent_days,
            "leave_days": attendance.leave_days
        }
        result.append(attendance_dict)
    return result

@app.put("/attendances/{attendance_id}", response_model=AttendanceResponse)
def update_attendance(attendance_id: int, attendance: AttendanceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    db_attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    if not db_attendance:
        raise HTTPException(status_code=404, detail="考勤记录不存在")
    for key, value in attendance.model_dump().items():
        setattr(db_attendance, key, value)
    db.commit()
    db.refresh(db_attendance)
    
    # 自动更新薪资记录的考勤扣款
    update_salary_from_attendance(db, attendance.employee_id, attendance.year_month)
    
    return db_attendance

def update_salary_from_attendance(db: Session, employee_id: int, year_month: str):
    """
    根据考勤数据自动更新薪资记录的考勤扣款
    """
    # 查找对应的考勤记录
    attendance = db.query(Attendance).filter(
        Attendance.employee_id == employee_id,
        Attendance.year_month == year_month
    ).first()
    
    if not attendance:
        return
    
    # 查找对应的薪资记录
    salary = db.query(Salary).filter(
        Salary.employee_id == employee_id,
        Salary.year_month == year_month
    ).first()
    
    if not salary:
        return
    
    # 获取员工基本工资（用于计算扣款）
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    base_salary = employee.base_salary if employee else salary.base_salary
    
    # 计算日工资（按21.75天计算）
    daily_wage = base_salary / 21.75 if base_salary > 0 else 0
    
    # 根据考勤数据计算扣款
    # 旷工扣款：旷工天数 × 日工资
    absence_deduction = round(attendance.absent_days * daily_wage, 2)
    
    # 请假扣款：请假天数 × 日工资
    leave_deduction = round(attendance.leave_days * daily_wage, 2)
    
    # 更新薪资记录的扣款和考勤天数
    salary.absence_days = attendance.absent_days
    salary.absence_deduction = absence_deduction
    salary.leave_days = attendance.leave_days
    salary.leave_deduction = leave_deduction
    
    # 重新计算应发工资
    salary.gross_salary = (
        salary.base_salary + salary.post_salary + salary.performance + 
        salary.commission + salary.full_attendance_bonus + 
        salary.allowance + salary.other - 
        absence_deduction - leave_deduction
    )
    
    # 重新计算个税
    salary.tax = calculate_tax(
        salary.gross_salary, 
        salary.social_insurance, 
        salary.housing_fund
    )
    
    # 重新计算实发工资
    salary.net_salary = (
        salary.gross_salary - 
        salary.social_insurance - 
        salary.housing_fund - 
        salary.tax
    )
    
    db.commit()

@app.delete("/attendances/{attendance_id}")
def delete_attendance(attendance_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    if not attendance:
        raise HTTPException(status_code=404, detail="考勤记录不存在")
    db.delete(attendance)
    db.commit()
    return {"message": "删除成功"}

# ====== 社保管理 API ======

@app.post("/social-insurances", response_model=SocialInsuranceResponse)
def create_social_insurance(insurance: SocialInsuranceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    # 自动计算
    company_total = round((float(insurance.pension_company or 0) + float(insurance.medical_company or 0) + 
                    float(insurance.medical_extra_company or 0) + float(insurance.unemployment_company or 0) + 
                    float(insurance.work_injury_company or 0)), 2)
    person_total = round((float(insurance.pension_person or 0) + float(insurance.medical_person or 0) + float(insurance.unemployment_person or 0)), 2)
    
    # 创建数据字典，确保company_total和person_total使用计算值
    insurance_data = insurance.model_dump()
    insurance_data['company_total'] = company_total
    insurance_data['person_total'] = person_total
    
    db_insurance = SocialInsurance(**insurance_data)
    db.add(db_insurance)
    db.commit()
    db.refresh(db_insurance)
    
    # 自动更新薪资记录的社保扣款
    update_salary_from_social_insurance(db, insurance.employee_id, insurance.year_month)
    
    return db_insurance

@app.get("/social-insurances")
def list_social_insurances(year_month: Optional[str] = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    query = db.query(SocialInsurance).join(Employee)
    if year_month:
        query = query.filter(SocialInsurance.year_month == year_month)
    social_insurances = query.all()
    
    # 转换数据，添加员工姓名和部门信息
    result = []
    for insurance in social_insurances:
        # 计算总缴费
        total = (insurance.company_total or 0) + (insurance.person_total or 0)
        insurance_dict = {
            "id": insurance.id,
            "employee_id": insurance.employee_id,
            "employee_name": insurance.employee.name if insurance.employee else "",
            "dept": insurance.employee.dept if insurance.employee else "",
            "year_month": insurance.year_month,
            "base": insurance.base,
            "pension_company": insurance.pension_company,
            "medical_company": insurance.medical_company,
            "medical_extra_company": insurance.medical_extra_company,
            "unemployment_company": insurance.unemployment_company,
            "work_injury_company": insurance.work_injury_company,
            "company_total": insurance.company_total,
            "pension_person": insurance.pension_person,
            "medical_person": insurance.medical_person,
            "unemployment_person": insurance.unemployment_person,
            "person_total": insurance.person_total,
            "total": total
        }
        result.append(insurance_dict)
    return result

@app.put("/social-insurances/{insurance_id}", response_model=SocialInsuranceResponse)
def update_social_insurance(insurance_id: int, insurance: SocialInsuranceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    db_insurance = db.query(SocialInsurance).filter(SocialInsurance.id == insurance_id).first()
    if not db_insurance:
        raise HTTPException(status_code=404, detail="社保记录不存在")
    
    # 自动计算
    company_total = round((float(insurance.pension_company or 0) + float(insurance.medical_company or 0) + 
                    float(insurance.medical_extra_company or 0) + float(insurance.unemployment_company or 0) + 
                    float(insurance.work_injury_company or 0)), 2)
    person_total = round((float(insurance.pension_person or 0) + float(insurance.medical_person or 0) + float(insurance.unemployment_person or 0)), 2)
    
    # 更新数据
    insurance_data = insurance.model_dump()
    insurance_data['company_total'] = company_total
    insurance_data['person_total'] = person_total
    
    for key, value in insurance_data.items():
        setattr(db_insurance, key, value)
    db.commit()
    db.refresh(db_insurance)
    
    # 自动更新薪资记录的社保扣款
    update_salary_from_social_insurance(db, insurance.employee_id, insurance.year_month)
    
    return db_insurance

def update_salary_from_social_insurance(db: Session, employee_id: int, year_month: str):
    """
    根据社保数据自动更新薪资记录的社保扣款
    """
    # 查找对应的社保记录
    insurance = db.query(SocialInsurance).filter(
        SocialInsurance.employee_id == employee_id,
        SocialInsurance.year_month == year_month
    ).first()
    
    if not insurance:
        return
    
    # 查找对应的薪资记录
    salary = db.query(Salary).filter(
        Salary.employee_id == employee_id,
        Salary.year_month == year_month
    ).first()
    
    if not salary:
        return
    
    # 更新薪资记录的社保扣款（个人缴纳部分）
    salary.social_insurance = insurance.person_total
    
    # 重新计算个税
    salary.tax = calculate_tax(
        salary.gross_salary, 
        salary.social_insurance, 
        salary.housing_fund
    )
    
    # 重新计算实发工资
    salary.net_salary = (
        salary.gross_salary - 
        salary.social_insurance - 
        salary.housing_fund - 
        salary.tax
    )
    
    db.commit()

@app.delete("/social-insurances/{insurance_id}")
def delete_social_insurance(insurance_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    insurance = db.query(SocialInsurance).filter(SocialInsurance.id == insurance_id).first()
    if not insurance:
        raise HTTPException(status_code=404, detail="社保记录不存在")
    db.delete(insurance)
    db.commit()
    return {"message": "删除成功"}

# ====== 公积金管理 API ======

@app.post("/housing-funds", response_model=HousingFundResponse)
def create_housing_fund(fund: HousingFundCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    total = float(fund.person or 0) + float(fund.company or 0)
    # 创建数据字典，确保total使用计算值
    fund_data = fund.model_dump()
    fund_data['total'] = total
    
    db_fund = HousingFund(**fund_data)
    db.add(db_fund)
    db.commit()
    db.refresh(db_fund)
    
    # 自动更新薪资记录的公积金扣款
    update_salary_from_housing_fund(db, fund.employee_id, fund.year_month)
    
    return db_fund

@app.get("/housing-funds")
def list_housing_funds(year_month: Optional[str] = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    query = db.query(HousingFund).join(Employee)
    if year_month:
        query = query.filter(HousingFund.year_month == year_month)
    housing_funds = query.all()
    
    # 转换数据，添加员工姓名和部门信息
    result = []
    for fund in housing_funds:
        fund_dict = {
            "id": fund.id,
            "employee_id": fund.employee_id,
            "employee_name": fund.employee.name if fund.employee else "",
            "dept": fund.employee.dept if fund.employee else "",
            "year_month": fund.year_month,
            "base": fund.base,
            "person": fund.person,
            "company": fund.company,
            "total": fund.total
        }
        result.append(fund_dict)
    return result

@app.put("/housing-funds/{fund_id}", response_model=HousingFundResponse)
def update_housing_fund(fund_id: int, fund: HousingFundCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    db_fund = db.query(HousingFund).filter(HousingFund.id == fund_id).first()
    if not db_fund:
        raise HTTPException(status_code=404, detail="公积金记录不存在")
    
    # 自动计算
    total = float(fund.person or 0) + float(fund.company or 0)
    
    # 更新数据
    fund_data = fund.model_dump()
    fund_data['total'] = total
    
    for key, value in fund_data.items():
        setattr(db_fund, key, value)
    db.commit()
    db.refresh(db_fund)
    
    # 自动更新薪资记录的公积金扣款
    update_salary_from_housing_fund(db, fund.employee_id, fund.year_month)
    
    return db_fund

def update_salary_from_housing_fund(db: Session, employee_id: int, year_month: str):
    """
    根据公积金数据自动更新薪资记录的公积金扣款
    """
    # 查找对应的公积金记录
    fund = db.query(HousingFund).filter(
        HousingFund.employee_id == employee_id,
        HousingFund.year_month == year_month
    ).first()
    
    if not fund:
        return
    
    # 查找对应的薪资记录
    salary = db.query(Salary).filter(
        Salary.employee_id == employee_id,
        Salary.year_month == year_month
    ).first()
    
    if not salary:
        return
    
    # 更新薪资记录的公积金扣款（个人缴纳部分）
    salary.housing_fund = fund.person
    
    # 重新计算个税
    salary.tax = calculate_tax(
        salary.gross_salary, 
        salary.social_insurance, 
        salary.housing_fund
    )
    
    # 重新计算实发工资
    salary.net_salary = (
        salary.gross_salary - 
        salary.social_insurance - 
        salary.housing_fund - 
        salary.tax
    )
    
    db.commit()

@app.delete("/housing-funds/{fund_id}")
def delete_housing_fund(fund_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    fund = db.query(HousingFund).filter(HousingFund.id == fund_id).first()
    if not fund:
        raise HTTPException(status_code=404, detail="公积金记录不存在")
    db.delete(fund)
    db.commit()
    return {"message": "删除成功"}

# 导入员工
@app.post("/employees/import")
async def import_employees(file: UploadFile = File(...), db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="请上传 Excel 文件")
    
    try:
        contents = await file.read()
        wb = openpyxl.load_workbook(contents)
        ws = wb.active
        
        # 读取表头
        headers = [cell.value for cell in ws[1]]
        print("Excel headers:", headers)
        
        # 映射列名
        column_map = {}
        for i, h in enumerate(headers):
            if h:
                h_str = str(h).strip()
                if '姓名' in h_str:
                    column_map['name'] = i
                elif '身份证' in h_str:
                    column_map['id_card'] = i
                elif '联系方式' in h_str or '联系' in h_str:
                    column_map['contact'] = i
                elif '部门' in h_str:
                    column_map['dept'] = i
                elif '公司' in h_str:
                    column_map['company'] = i
                elif '职位' in h_str or '岗位' in h_str:
                    column_map['position'] = i
                elif '基本工资' in h_str:
                    column_map['base_salary'] = i
                elif '津贴' in h_str or '岗位工资' in h_str:
                    column_map['allowances'] = i
                elif '薪金总额' in h_str or '总额' in h_str:
                    column_map['total_salary'] = i
                elif '入职日期' in h_str or '入职时间' in h_str or '入职' in h_str:
                    column_map['entry_date'] = i
                elif '离职日期' in h_str or '离职时间' in h_str or '离职' in h_str:
                    column_map['leave_date'] = i
        
        # 读取数据
        imported = 0
        errors = []
        for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if not row[0]:  # 跳过空行
                continue
            
            try:
                emp_data = {}
                if 'name' in column_map:
                    name = row[column_map['name']]
                    if name:
                        emp_data['name'] = str(name).strip()
                
                if not emp_data.get('name'):
                    errors.append(f"第{row_idx}行: 缺少姓名")
                    continue
                
                if 'id_card' in column_map:
                    val = row[column_map['id_card']]
                    if val:
                        emp_data['id_card'] = str(val).strip()
                
                if 'contact' in column_map:
                    val = row[column_map['contact']]
                    if val:
                        emp_data['contact'] = str(val).strip()
                
                if 'dept' in column_map:
                    val = row[column_map['dept']]
                    if val:
                        emp_data['dept'] = str(val).strip()
                
                if 'company' in column_map:
                    val = row[column_map['company']]
                    if val:
                        emp_data['company'] = str(val).strip()
                
                if 'position' in column_map:
                    val = row[column_map['position']]
                    if val:
                        emp_data['position'] = str(val).strip()
                
                if 'base_salary' in column_map:
                    val = row[column_map['base_salary']]
                    if val is not None:
                        emp_data['base_salary'] = float(val)
                
                if 'allowances' in column_map:
                    val = row[column_map['allowances']]
                    if val is not None:
                        emp_data['allowances'] = float(val)
                
                if 'total_salary' in column_map:
                    val = row[column_map['total_salary']]
                    if val is not None:
                        emp_data['total_salary'] = float(val)
                
                if 'entry_date' in column_map:
                    val = row[column_map['entry_date']]
                    if val:
                        if isinstance(val, datetime):
                            emp_data['entry_date'] = val.date().isoformat()
                        else:
                            emp_data['entry_date'] = str(val).strip()
                
                if 'leave_date' in column_map:
                    val = row[column_map['leave_date']]
                    if val:
                        if isinstance(val, datetime):
                            emp_data['leave_date'] = val.date().isoformat()
                        else:
                            emp_data['leave_date'] = str(val).strip()
                
                # 检查是否已存在（按姓名+身份证）
                existing = db.query(Employee).filter(
                    Employee.name == emp_data['name'],
                    Employee.id_card == emp_data.get('id_card')
                ).first()
                
                if existing:
                    # 更新
                    for k, v in emp_data.items():
                        if k in ('entry_date', 'leave_date') and v:
                            try:
                                v = date.fromisoformat(v)
                            except:
                                v = None
                        setattr(existing, k, v)
                else:
                    # 新增
                    emp = Employee(**emp_data)
                    db.add(emp)
                
                imported += 1
                
            except Exception as e:
                errors.append(f"第{row_idx}行: {str(e)}")
        
        db.commit()
        
        return {
            "message": f"导入成功，共处理 {imported} 条数据",
            "imported": imported,
            "errors": errors[:10]  # 最多返回10个错误
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
