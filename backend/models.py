# 数据库模型
from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

# 员工表
class Employee(Base):
    __tablename__ = 'employees'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False, index=True)  # 姓名
    id_card = Column(String(18), index=True)  # 身份证
    contact = Column(String(20))  # 联系方式
    dept = Column(String(50))  # 部门
    company = Column(String(50))  # 公司
    position = Column(String(50))  # 职位
    base_salary = Column(Float, default=0)  # 基本工资
    allowances = Column(Float, default=0)  # 各项津贴
    total_salary = Column(Float, default=0)  # 薪金总额
    entry_date = Column(Date)  # 入职时间
    leave_date = Column(Date)  # 离职时间
    status = Column(String(20), default='在职')  # 在职/离职
    
    # 关系
    salaries = relationship("Salary", back_populates="employee")
    attendances = relationship("Attendance", back_populates="employee")
    social_insurances = relationship("SocialInsurance", back_populates="employee")
    housing_funds = relationship("HousingFund", back_populates="employee")

# 薪资明细表
class Salary(Base):
    __tablename__ = 'salaries'
    
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey('employees.id'), index=True)
    year_month = Column(String(7), index=True)  # 年月 2023-04
    
    # 工资结构
    base_salary = Column(Float, default=0)  # 基本工资
    post_salary = Column(Float, default=0)  # 岗位工资
    performance = Column(Float, default=0)  # 绩效
    commission = Column(Float, default=0)  # 提成
    
    # 考勤扣款
    absence_days = Column(Float, default=0)  # 缺勤天数
    absence_deduction = Column(Float, default=0)  # 缺勤扣款
    leave_days = Column(Float, default=0)  # 事假天数
    leave_deduction = Column(Float, default=0)  # 事假扣款
    
    # 补贴奖金
    full_attendance_bonus = Column(Float, default=0)  # 全勤奖
    allowance = Column(Float, default=0)  # 补贴
    other = Column(Float, default=0)  # 其他
    
    # 计算字段
    gross_salary = Column(Float, default=0)  # 应发工资
    
    # 扣款
    social_insurance = Column(Float, default=0)  # 社保
    housing_fund = Column(Float, default=0)  # 公积金
    tax = Column(Float, default=0)  # 个税
    net_salary = Column(Float, default=0)  # 实发工资
    
    created_at = Column(DateTime, default=datetime.now)
    
    employee = relationship("Employee", back_populates="salaries")

# 考勤表
class Attendance(Base):
    __tablename__ = 'attendances'
    
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey('employees.id'), index=True)
    year_month = Column(String(7), index=True)
    
    late_count = Column(Integer, default=0)  # 迟到次数
    late_minutes = Column(Integer, default=0)  # 迟到分钟数
    early_leave_count = Column(Integer, default=0)  # 早退次数
    early_leave_minutes = Column(Integer, default=0)
    forgot_card_count = Column(Integer, default=0)  # 忘记打卡
    work_days = Column(Float, default=0)  # 实际出勤天数
    required_days = Column(Float, default=21.75)  # 应出勤天数
    business_trip_days = Column(Float, default=0)  # 出差
    absent_days = Column(Float, default=0)  # 旷工
    leave_days = Column(Float, default=0)  # 请假
    
    employee = relationship("Employee", back_populates="attendances")

# 社保明细
class SocialInsurance(Base):
    __tablename__ = 'social_insurances'
    
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey('employees.id'), index=True)
    year_month = Column(String(7), index=True)
    
    base = Column(Float, default=0)  # 缴费基数
    
    # 公司部分
    pension_company = Column(Float, default=0)  # 养老16%
    medical_company = Column(Float, default=0)  # 医疗8.5%
    medical_extra_company = Column(Float, default=0)  # 附加医疗1.5%
    unemployment_company = Column(Float, default=0)  # 失业0.5%
    work_injury_company = Column(Float, default=0)  # 工伤0.256%
    company_total = Column(Float, default=0)  # 公司合计
    
    # 个人部分
    pension_person = Column(Float, default=0)  # 养老8%
    medical_person = Column(Float, default=0)  # 医疗2%
    unemployment_person = Column(Float, default=0)  # 失业0.5%
    person_total = Column(Float, default=0)  # 个人合计
    
    employee = relationship("Employee", back_populates="social_insurances")

# 公积金明细
class HousingFund(Base):
    __tablename__ = 'housing_funds'
    
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey('employees.id'), index=True)
    year_month = Column(String(7), index=True)
    
    base = Column(Float, default=0)  # 缴费基数
    
    person = Column(Float, default=0)  # 个人7%
    company = Column(Float, default=0)  # 公司7%
    total = Column(Float, default=0)  # 合计
    
    employee = relationship("Employee", back_populates="housing_funds")

# 用户表（用于认证）
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(100), nullable=False)
    role = Column(String(20), default='user')  # user 或 admin
