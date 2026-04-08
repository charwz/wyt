const { defineComponent, ref, computed } = Vue;

export const Salaries = defineComponent({
    props: {
        salaries: Array,
        employees: Array,
        currentMonth: String
    },
    emits: ['load-salaries'],
    setup(props, { emit }) {
        const salaryDialogVisible = ref(false);
        const editingSalary = ref(null);
        const salaryForm = ref({
            employee_id: null, year_month: props.currentMonth,
            base_salary: 0, post_salary: 0, performance: 0, commission: 0,
            absence_days: 0, absence_deduction: 0, leave_days: 0, leave_deduction: 0,
            full_attendance_bonus: 0, allowance: 0, other: 0,
            social_insurance: 0, housing_fund: 0, tax: 0
        });
        
        const API = 'http://localhost:8000';
        
        const totalGross = computed(() => props.salaries.reduce((sum, s) => sum + (s.gross_salary || 0), 0));
        const totalSocial = computed(() => props.salaries.reduce((sum, s) => sum + (s.social_insurance || 0), 0));
        const totalHousing = computed(() => props.salaries.reduce((sum, s) => sum + (s.housing_fund || 0), 0));
        const totalNet = computed(() => props.salaries.reduce((sum, s) => sum + (s.net_salary || 0), 0));
        
        const calculatedGross = computed(() => {
            const s = salaryForm.value;
            return (
                Number(s.base_salary || 0) + 
                Number(s.post_salary || 0) + 
                Number(s.performance || 0) + 
                Number(s.commission || 0) + 
                Number(s.full_attendance_bonus || 0) + 
                Number(s.allowance || 0) + 
                Number(s.other || 0) - 
                Number(s.absence_deduction || 0) - 
                Number(s.leave_deduction || 0)
            ).toFixed(2);
        });
        
        const calculatedNet = computed(() => {
            const gross = parseFloat(calculatedGross.value) || 0;
            const s = salaryForm.value;
            return (
                gross - 
                Number(s.social_insurance || 0) - 
                Number(s.housing_fund || 0) - 
                Number(s.tax || 0)
            ).toFixed(2);
        });
        
        const showSalaryDialog = (sal = null) => {
            editingSalary.value = sal;
            salaryForm.value = sal ? {...sal} : {
                employee_id: null, year_month: props.currentMonth,
                base_salary: 0, post_salary: 0, performance: 0, commission: 0,
                absence_days: 0, absence_deduction: 0, leave_days: 0, leave_deduction: 0,
                full_attendance_bonus: 0, allowance: 0, other: 0,
                social_insurance: 0, housing_fund: 0, tax: 0
            };
            salaryDialogVisible.value = true;
        };
        
        const onEmployeeChange = (empId) => {
            const emp = props.employees.find(e => e.id === empId);
            if (emp) {
                salaryForm.value.base_salary = emp.base_salary || 0;
                salaryForm.value.post_salary = 0;
            }
        };
        
        const saveSalary = async () => {
            try {
                if (editingSalary.value?.id) {
                    await axios.put(`${API}/salaries/${editingSalary.value.id}`, salaryForm.value);
                } else {
                    await axios.post(`${API}/salaries`, salaryForm.value);
                }
                salaryDialogVisible.value = false;
                emit('load-salaries');
            } catch(e) { console.error(e); }
        };
        
        const generateMonths = () => {
            const months = [];
            const today = new Date();
            const currentYear = today.getFullYear();
            const currentMonth = today.getMonth() + 1;
            
            for (let i = 0; i < 12; i++) {
                let year = currentYear;
                let month = currentMonth - i;
                if (month <= 0) {
                    year--;
                    month += 12;
                }
                const monthStr = month.toString().padStart(2, '0');
                const value = `${year}-${monthStr}`;
                const label = `${year}年${month}月`;
                months.push({ value, label });
            }
            return months;
        };
        
        const months = ref(generateMonths());
        
        const exportToExcel = () => {
            const exportData = props.salaries.map(item => ({
                'ID': item.id,
                '姓名': item.employee_name,
                '部门': item.dept,
                '基本工资': item.base_salary,
                '岗位工资': item.post_salary,
                '绩效': item.performance,
                '提成': item.commission,
                '全勤奖': item.full_attendance_bonus,
                '补贴': item.allowance,
                '考勤扣款': item.absence_deduction,
                '应发工资': item.gross_salary,
                '社保': item.social_insurance,
                '公积金': item.housing_fund,
                '个税': item.tax,
                '实发工资': item.net_salary
            }));
            
            const wb = XLSX.utils.book_new();
            const ws = XLSX.utils.json_to_sheet(exportData);
            XLSX.utils.book_append_sheet(wb, ws, '薪资明细');
            XLSX.writeFile(wb, `薪资明细_${props.currentMonth}.xlsx`);
        };
        
        return {
            salaryDialogVisible,
            editingSalary,
            salaryForm,
            totalGross,
            totalSocial,
            totalHousing,
            totalNet,
            showSalaryDialog,
            onEmployeeChange,
            saveSalary,
            months,
            exportToExcel,
            calculatedGross,
            calculatedNet
        };
    },
    template: `
        <div class="card">
            <div class="card-header">
                <div>
                    <div class="card-title">薪资明细 - {{ currentMonth }}</div>
                    <div class="card-subtitle">共 {{ salaries.length }} 条记录</div>
                </div>
                <div class="page-actions">
                    <select v-model="$parent.currentMonth" @change="$emit('load-salaries')" class="form-select" style="width: 140px;">
                        <option v-for="month in months" :key="month.value" :value="month.value">{{ month.label }}</option>
                    </select>
                    <button class="btn btn-success" @click="exportToExcel">
                        <span>📊</span> 导出 Excel
                    </button>
                    <button class="btn btn-primary" @click="showSalaryDialog()">
                        <span>+</span> 新增薪资
                    </button>
                </div>
            </div>
            <div class="card-body" style="padding: 0;">
                <div class="table-container">
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>员工</th>
                                <th>部门</th>
                                <th>基本工资</th>
                                <th>岗位工资</th>
                                <th>绩效</th>
                                <th>提成</th>
                                <th>应发</th>
                                <th>社保</th>
                                <th>公积金</th>
                                <th>个税</th>
                                <th>实发</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="salary in salaries" :key="salary.id">
                                <td>
                                    <div style="font-weight: 600;">{{ salary.employee_name }}</div>
                                </td>
                                <td>
                                    <span class="badge badge-primary">{{ salary.dept || '未分配' }}</span>
                                </td>
                                <td>¥{{ salary.base_salary?.toLocaleString() || 0 }}</td>
                                <td>¥{{ salary.post_salary?.toLocaleString() || 0 }}</td>
                                <td>¥{{ salary.performance?.toLocaleString() || 0 }}</td>
                                <td>¥{{ salary.commission?.toLocaleString() || 0 }}</td>
                                <td style="font-weight: 600; color: var(--primary-600);">¥{{ salary.gross_salary?.toLocaleString() || 0 }}</td>
                                <td>¥{{ salary.social_insurance?.toLocaleString() || 0 }}</td>
                                <td>¥{{ salary.housing_fund?.toLocaleString() || 0 }}</td>
                                <td>¥{{ salary.tax?.toLocaleString() || 0 }}</td>
                                <td style="font-weight: 700; color: var(--success-600);">¥{{ salary.net_salary?.toLocaleString() || 0 }}</td>
                                <td>
                                    <button class="btn btn-sm" @click="showSalaryDialog(salary)" style="background: var(--primary-50); color: var(--primary-600);">编辑</button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
        
        <!-- 薪资合计卡片 -->
        <div class="stats-grid" style="margin-top: 24px;">
            <div class="stat-card">
                <div class="stat-icon">💰</div>
                <div class="stat-label">应发合计</div>
                <div class="stat-value">¥{{ totalGross.toLocaleString() }}</div>
            </div>
            <div class="stat-card success">
                <div class="stat-icon">🏦</div>
                <div class="stat-label">实发合计</div>
                <div class="stat-value">¥{{ totalNet.toLocaleString() }}</div>
            </div>
            <div class="stat-card warning">
                <div class="stat-icon">📊</div>
                <div class="stat-label">社保合计</div>
                <div class="stat-value">¥{{ totalSocial.toLocaleString() }}</div>
            </div>
            <div class="stat-card danger">
                <div class="stat-icon">🏠</div>
                <div class="stat-label">公积金合计</div>
                <div class="stat-value">¥{{ totalHousing.toLocaleString() }}</div>
            </div>
        </div>
        
        <!-- 薪资弹窗 -->
        <div v-if="salaryDialogVisible" class="modal-overlay" @click.self="salaryDialogVisible = false">
            <div class="modal-container">
                <div class="modal-header">
                    <div>
                        <h3 class="modal-title">{{ editingSalary?.id ? '编辑薪资' : '新增薪资' }}</h3>
                        <p class="modal-subtitle">填写员工薪资信息，系统将自动计算应发和实发工资</p>
                    </div>
                    <button class="modal-close" @click="salaryDialogVisible = false">&times;</button>
                </div>
                
                <div class="modal-body">
                    <!-- 基本信息 -->
                    <div class="form-grid">
                        <div class="form-group">
                            <label class="form-label">选择员工 <span style="color: var(--danger-500);">*</span></label>
                            <select v-model="salaryForm.employee_id" @change="onEmployeeChange" class="form-select">
                                <option value="">请选择员工</option>
                                <option v-for="emp in employees" :key="emp.id" :value="emp.id">{{ emp.name }} - {{ emp.dept }}</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label class="form-label">月份 <span style="color: var(--danger-500);">*</span></label>
                            <input type="month" v-model="salaryForm.year_month" class="form-input">
                        </div>
                    </div>
                    
                    <!-- 工资结构 -->
                    <div class="section-divider">
                        <h4 class="section-title">💰 工资结构</h4>
                        <p class="section-subtitle">基本工资、岗位工资、绩效和提成</p>
                    </div>
                    
                    <div class="form-grid">
                        <div class="form-group">
                            <label class="form-label">基本工资</label>
                            <input type="number" v-model="salaryForm.base_salary" min="0" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">岗位工资</label>
                            <input type="number" v-model="salaryForm.post_salary" min="0" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">绩效工资</label>
                            <input type="number" v-model="salaryForm.performance" min="0" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">提成</label>
                            <input type="number" v-model="salaryForm.commission" min="0" class="form-input">
                        </div>
                    </div>
                    
                    <!-- 考勤扣款 -->
                    <div class="section-divider">
                        <h4 class="section-title">📅 考勤扣款</h4>
                        <p class="section-subtitle">缺勤和事假将自动计算扣款</p>
                    </div>
                    
                    <div class="form-grid">
                        <div class="form-group">
                            <label class="form-label">缺勤天数</label>
                            <input type="number" v-model="salaryForm.absence_days" min="0" step="0.5" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">缺勤扣款</label>
                            <input type="number" v-model="salaryForm.absence_deduction" min="0" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">事假天数</label>
                            <input type="number" v-model="salaryForm.leave_days" min="0" step="0.5" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">事假扣款</label>
                            <input type="number" v-model="salaryForm.leave_deduction" min="0" class="form-input">
                        </div>
                    </div>
                    
                    <!-- 补贴奖金 -->
                    <div class="section-divider">
                        <h4 class="section-title">🎁 补贴奖金</h4>
                        <p class="section-subtitle">全勤奖、补贴和其他收入</p>
                    </div>
                    
                    <div class="form-grid">
                        <div class="form-group">
                            <label class="form-label">全勤奖</label>
                            <input type="number" v-model="salaryForm.full_attendance_bonus" min="0" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">补贴</label>
                            <input type="number" v-model="salaryForm.allowance" min="0" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">其他</label>
                            <input type="number" v-model="salaryForm.other" min="0" class="form-input">
                        </div>
                    </div>
                    
                    <!-- 社保公积金 -->
                    <div class="section-divider">
                        <h4 class="section-title">🏥 社保公积金</h4>
                        <p class="section-subtitle">社保、公积金和个人所得税</p>
                    </div>
                    
                    <div class="form-grid">
                        <div class="form-group">
                            <label class="form-label">社保</label>
                            <input type="number" v-model="salaryForm.social_insurance" min="0" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">公积金</label>
                            <input type="number" v-model="salaryForm.housing_fund" min="0" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">个人所得税</label>
                            <input type="number" v-model="salaryForm.tax" min="0" class="form-input">
                            <span class="form-hint">留空将自动计算</span>
                        </div>
                    </div>
                    
                    <!-- 实时计算预览 -->
                    <div class="calculation-preview">
                        <div class="calculation-title">💡 实时计算预览</div>
                        <div class="calculation-row">
                            <span class="calculation-label">应发工资</span>
                            <span class="calculation-value">¥{{ calculatedGross }}</span>
                        </div>
                        <div class="calculation-row">
                            <span class="calculation-label">扣除合计 (社保+公积金+个税)</span>
                            <span class="calculation-value">
                                ¥{{ (Number(salaryForm.social_insurance || 0) + Number(salaryForm.housing_fund || 0) + Number(salaryForm.tax || 0)).toFixed(2) }}
                            </span>
                        </div>
                        <div class="calculation-row">
                            <span class="calculation-label">实发工资</span>
                            <span class="calculation-value">¥{{ calculatedNet }}</span>
                        </div>
                    </div>
                </div>
                
                <div class="modal-footer">
                    <button class="btn btn-secondary" @click="salaryDialogVisible = false">取消</button>
                    <button class="btn btn-primary" @click="saveSalary">保存薪资记录</button>
                </div>
            </div>
        </div>
    `
});
