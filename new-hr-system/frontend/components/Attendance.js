const { defineComponent, ref } = Vue;

export const Attendance = defineComponent({
    props: {
        attendances: Array,
        employees: Array,
        currentMonth: String
    },
    emits: ['load-attendances'],
    setup(props, { emit }) {
        const attendanceDialogVisible = ref(false);
        const editingAttendance = ref(null);
        const attendanceForm = ref({
            employee_id: null, year_month: props.currentMonth,
            late_count: 0, late_minutes: 0, early_leave_count: 0, early_leave_minutes: 0,
            forgot_card_count: 0, work_days: 0, required_days: 21.75,
            business_trip_days: 0, absent_days: 0, leave_days: 0
        });
        
        const API = 'http://localhost:8000';
        
        const showAttendanceDialog = (att = null) => {
            editingAttendance.value = att;
            attendanceForm.value = att ? {...att} : {
                employee_id: null, year_month: props.currentMonth,
                late_count: 0, late_minutes: 0, early_leave_count: 0, early_leave_minutes: 0,
                forgot_card_count: 0, work_days: 0, required_days: 21.75,
                business_trip_days: 0, absent_days: 0, leave_days: 0
            };
            attendanceDialogVisible.value = true;
        };
        
        const saveAttendance = async () => {
            try {
                await axios.post(`${API}/attendances`, attendanceForm.value);
                attendanceDialogVisible.value = false;
                emit('load-attendances');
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
            const exportData = props.attendances.map(item => ({
                'ID': item.id,
                '姓名': item.employee_name,
                '部门': item.dept,
                '迟到次数': item.late_count,
                '迟到分钟': item.late_minutes,
                '早退次数': item.early_leave_count,
                '早退分钟': item.early_leave_minutes,
                '忘打卡': item.forgot_card_count,
                '实际出勤': item.work_days,
                '应出勤': item.required_days,
                '出差天数': item.business_trip_days,
                '旷工天数': item.absent_days,
                '请假天数': item.leave_days
            }));
            
            // 创建工作簿
            const wb = XLSX.utils.book_new();
            const ws = XLSX.utils.json_to_sheet(exportData);
            
            // 添加工作表到工作簿
            XLSX.utils.book_append_sheet(wb, ws, '考勤记录');
            
            // 导出文件
            XLSX.writeFile(wb, `考勤记录_${props.currentMonth}.xlsx`);
        };
        
        return {
            attendanceDialogVisible,
            editingAttendance,
            attendanceForm,
            showAttendanceDialog,
            saveAttendance,
            months,
            exportToExcel
        };
    },
    template: `
        <div class="card">
            <div class="table-header">
                <h3>考勤记录 - {{ currentMonth }}</h3>
                <div>
                    <el-select v-model="currentMonth" placeholder="选择月份" @change="$emit('load-attendances')">
                        <el-option v-for="month in months" :key="month.value" :label="month.label" :value="month.value"></el-option>
                    </el-select>
                    <el-button type="primary" @click="showAttendanceDialog()">+ 新增考勤</el-button>
                    <el-button type="success" @click="exportToExcel">导出 Excel</el-button>
                </div>
            </div>
            <el-table :data="attendances" style="width: 100%">
                <el-table-column prop="id" label="ID" width="60"></el-table-column>
                <el-table-column prop="employee_name" label="姓名" width="120"></el-table-column>
                <el-table-column prop="dept" label="部门" width="120"></el-table-column>
                <el-table-column prop="late_count" label="迟到" width="70"></el-table-column>
                <el-table-column prop="late_minutes" label="迟到分钟" width="90"></el-table-column>
                <el-table-column prop="early_leave_count" label="早退" width="70"></el-table-column>
                <el-table-column prop="forgot_card_count" label="忘打卡" width="80"></el-table-column>
                <el-table-column prop="work_days" label="出勤天数" width="90"></el-table-column>
                <el-table-column prop="required_days" label="应出勤" width="80"></el-table-column>
                <el-table-column prop="business_trip_days" label="出差" width="70"></el-table-column>
                <el-table-column prop="absent_days" label="旷工" width="70"></el-table-column>
                <el-table-column prop="leave_days" label="请假" width="70"></el-table-column>
                <el-table-column label="操作" width="80">
                    <template #default="scope">
                        <el-button size="small" @click="showAttendanceDialog(scope.row)">编辑</el-button>
                    </template>
                </el-table-column>
            </el-table>
        </div>
        
        <!-- 考勤弹窗 -->
        <el-dialog v-model="attendanceDialogVisible" :title="editingAttendance?.id ? '编辑考勤' : '新增考勤'" width="600px">
            <el-form :model="attendanceForm" label-width="100px">
                <el-form-item label="员工">
                    <el-select v-model="attendanceForm.employee_id" placeholder="选择员工">
                        <el-option v-for="emp in employees" :key="emp.id" :label="emp.name" :value="emp.id"></el-option>
                    </el-select>
                </el-form-item>
                <el-form-item label="月份">
                    <el-input v-model="attendanceForm.year_month"></el-input>
                </el-form-item>
                <div class="form-section">
                    <div class="form-section-title">考勤情况</div>
                    <div class="form-row">
                        <el-form-item label="迟到次数">
                            <el-input-number v-model="attendanceForm.late_count" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="迟到分钟">
                            <el-input-number v-model="attendanceForm.late_minutes" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="早退次数">
                            <el-input-number v-model="attendanceForm.early_leave_count" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="早退分钟">
                            <el-input-number v-model="attendanceForm.early_leave_minutes" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="忘打卡">
                            <el-input-number v-model="attendanceForm.forgot_card_count" :min="0"></el-input-number>
                        </el-form-item>
                    </div>
                </div>
                <div class="form-section">
                    <div class="form-section-title">出勤统计</div>
                    <div class="form-row">
                        <el-form-item label="实际出勤">
                            <el-input-number v-model="attendanceForm.work_days" :min="0" :step="0.5"></el-input-number>
                        </el-form-item>
                        <el-form-item label="应出勤">
                            <el-input-number v-model="attendanceForm.required_days" :min="0" :step="0.5"></el-input-number>
                        </el-form-item>
                        <el-form-item label="出差天数">
                            <el-input-number v-model="attendanceForm.business_trip_days" :min="0" :step="0.5"></el-input-number>
                        </el-form-item>
                        <el-form-item label="旷工天数">
                            <el-input-number v-model="attendanceForm.absent_days" :min="0" :step="0.5"></el-input-number>
                        </el-form-item>
                        <el-form-item label="请假天数">
                            <el-input-number v-model="attendanceForm.leave_days" :min="0" :step="0.5"></el-input-number>
                        </el-form-item>
                    </div>
                </div>
            </el-form>
            <template #footer>
                <el-button @click="attendanceDialogVisible = false">取消</el-button>
                <el-button type="primary" @click="saveAttendance">保存</el-button>
            </template>
        </el-dialog>
    `
});