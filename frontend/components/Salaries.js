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
        
        // 前端自动计算应发工资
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
        
        // 前端自动计算实发工资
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
                // 注意：Employee 模型没有 post_salary 字段，所以不自动填充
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
        
        // 生成动态月份选项
        const generateMonths = () => {
            const months = [];
            const today = new Date();
            const currentYear = today.getFullYear();
            const currentMonth = today.getMonth() + 1;
            
            // 生成当前月及前11个月的选项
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
        
        // 导出为 Excel
        const exportToExcel = () => {
            // 准备导出数据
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
            
            // 创建工作簿
            const wb = XLSX.utils.book_new();
            const ws = XLSX.utils.json_to_sheet(exportData);
            
            // 添加工作表到工作簿
            XLSX.utils.book_append_sheet(wb, ws, '薪资明细');
            
            // 导出文件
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
            <div class="table-header">
                <h3>薪资明细 - {{ currentMonth }}</h3>
                <div>
                    <el-select v-model="currentMonth" placeholder="选择月份" @change="$emit('load-salaries')">
                        <el-option v-for="month in months" :key="month.value" :label="month.label" :value="month.value"></el-option>
                    </el-select>
                    <el-button type="primary" @click="showSalaryDialog()">+ 新增薪资</el-button>
                    <el-button type="success" @click="exportToExcel">导出 Excel</el-button>
                </div>
            </div>
            <el-table :data="salaries" style="width: 100%">
                <el-table-column prop="id" label="ID" width="60"></el-table-column>
                <el-table-column prop="employee_name" label="姓名" width="120"></el-table-column>
                <el-table-column prop="dept" label="部门" width="120"></el-table-column>
                <el-table-column prop="base_salary" label="基本工资" width="100"></el-table-column>
                <el-table-column prop="post_salary" label="岗位工资" width="100"></el-table-column>
                <el-table-column prop="performance" label="绩效" width="80"></el-table-column>
                <el-table-column prop="commission" label="提成" width="80"></el-table-column>
                <el-table-column prop="full_attendance_bonus" label="全勤奖" width="80"></el-table-column>
                <el-table-column prop="allowance" label="补贴" width="80"></el-table-column>
                <el-table-column prop="absence_deduction" label="考勤扣款" width="90"></el-table-column>
                <el-table-column prop="gross_salary" label="应发工资" width="100"></el-table-column>
                <el-table-column prop="social_insurance" label="社保" width="80"></el-table-column>
                <el-table-column prop="housing_fund" label="公积金" width="80"></el-table-column>
                <el-table-column prop="tax" label="个税" width="80"></el-table-column>
                <el-table-column prop="net_salary" label="实发工资" width="100"></el-table-column>
                <el-table-column label="操作" width="100">
                    <template #default="scope">
                        <el-button size="small" @click="showSalaryDialog(scope.row)">编辑</el-button>
                    </template>
                </el-table-column>
            </el-table>
            
            <div style="margin-top: 20px; text-align: right; padding: 15px; background: #f5f7fa; border-radius: 4px;">
                <span style="margin-right: 30px;">应发合计: <strong>¥{{ totalGross.toLocaleString() }}</strong></span>
                <span style="margin-right: 30px;">社保合计: <strong>¥{{ totalSocial.toLocaleString() }}</strong></span>
                <span style="margin-right: 30px;">公积金合计: <strong>¥{{ totalHousing.toLocaleString() }}</strong></span>
                <span>实发合计: <strong>¥{{ totalNet.toLocaleString() }}</strong></span>
            </div>
        </div>
        
        <!-- 薪资弹窗 -->
        <el-dialog v-model="salaryDialogVisible" :title="editingSalary?.id ? '编辑薪资' : '新增薪资'" width="700px">
            <el-form :model="salaryForm" label-width="100px">
                <el-form-item label="员工">
                    <el-select v-model="salaryForm.employee_id" placeholder="选择员工" @change="onEmployeeChange">
                        <el-option v-for="emp in employees" :key="emp.id" :label="emp.name" :value="emp.id"></el-option>
                    </el-select>
                </el-form-item>
                <el-form-item label="月份">
                    <el-input v-model="salaryForm.year_month"></el-input>
                </el-form-item>
                
                <div class="form-section">
                    <div class="form-section-title">工资结构</div>
                    <div class="form-row">
                        <el-form-item label="基本工资">
                            <el-input-number v-model="salaryForm.base_salary" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="岗位工资">
                            <el-input-number v-model="salaryForm.post_salary" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="绩效">
                            <el-input-number v-model="salaryForm.performance" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="提成">
                            <el-input-number v-model="salaryForm.commission" :min="0"></el-input-number>
                        </el-form-item>
                    </div>
                </div>
                
                <div class="form-section">
                    <div class="form-section-title">考勤扣款</div>
                    <div class="form-row">
                        <el-form-item label="缺勤天数">
                            <el-input-number v-model="salaryForm.absence_days" :min="0" :step="0.5"></el-input-number>
                        </el-form-item>
                        <el-form-item label="缺勤扣款">
                            <el-input-number v-model="salaryForm.absence_deduction" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="事假天数">
                            <el-input-number v-model="salaryForm.leave_days" :min="0" :step="0.5"></el-input-number>
                        </el-form-item>
                        <el-form-item label="事假扣款">
                            <el-input-number v-model="salaryForm.leave_deduction" :min="0"></el-input-number>
                        </el-form-item>
                    </div>
                </div>
                
                <div class="form-section">
                    <div class="form-section-title">补贴奖金</div>
                    <div class="form-row">
                        <el-form-item label="全勤奖">
                            <el-input-number v-model="salaryForm.full_attendance_bonus" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="补贴">
                            <el-input-number v-model="salaryForm.allowance" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="其他">
                            <el-input-number v-model="salaryForm.other" :min="0"></el-input-number>
                        </el-form-item>
                    </div>
                </div>
                
                <div class="form-section">
                    <div class="form-section-title">社保公积金</div>
                    <div class="form-row">
                        <el-form-item label="社保">
                            <el-input-number v-model="salaryForm.social_insurance" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="公积金">
                            <el-input-number v-model="salaryForm.housing_fund" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="个税">
                            <el-input-number v-model="salaryForm.tax" :min="0"></el-input-number>
                        </el-form-item>
                    </div>
                </div>
            </el-form>
            <template #footer>
                <el-button @click="salaryDialogVisible = false">取消</el-button>
                <el-button type="primary" @click="saveSalary">保存</el-button>
            </template>
        </el-dialog>
    `
});