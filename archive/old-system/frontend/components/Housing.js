const { defineComponent, ref, computed } = Vue;

export const Housing = defineComponent({
    props: {
        housingFunds: Array,
        employees: Array,
        currentMonth: String
    },
    emits: ['load-housing-funds'],
    setup(props, { emit }) {
        const housingDialogVisible = ref(false);
        const editingHousing = ref(null);
        const housingForm = ref({
            employee_id: null, year_month: props.currentMonth,
            base: 0, person: 0, company: 0, total: 0
        });
        
        const API = 'http://localhost:8000';
        
        const totalHousingFund = computed(() => props.housingFunds.reduce((sum, h) => sum + (h.total || 0), 0));
        
        const showHousingDialog = (hou = null) => {
            editingHousing.value = hou;
            housingForm.value = hou ? {...hou} : {
                employee_id: null, year_month: props.currentMonth,
                base: 0, person: 0, company: 0, total: 0
            };
            housingDialogVisible.value = true;
        };
        
        const saveHousing = async () => {
            try {
                await axios.post(`${API}/housing-funds`, housingForm.value);
                housingDialogVisible.value = false;
                emit('load-housing-funds');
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
            const exportData = props.housingFunds.map(item => ({
                'ID': item.id,
                '姓名': item.employee_name,
                '部门': item.dept,
                '缴费基数': item.base,
                '个人7%': item.person,
                '公司7%': item.company,
                '合计': item.total
            }));
            
            // 创建工作簿
            const wb = XLSX.utils.book_new();
            const ws = XLSX.utils.json_to_sheet(exportData);
            
            // 添加工作表到工作簿
            XLSX.utils.book_append_sheet(wb, ws, '公积金明细');
            
            // 导出文件
            XLSX.writeFile(wb, `公积金明细_${props.currentMonth}.xlsx`);
        };
        
        return {
            housingDialogVisible,
            editingHousing,
            housingForm,
            totalHousingFund,
            showHousingDialog,
            saveHousing,
            months,
            exportToExcel
        };
    },
    template: `
        <div class="card">
            <div class="table-header">
                <h3>公积金明细 - {{ currentMonth }}</h3>
                <div>
                    <el-select v-model="currentMonth" placeholder="选择月份" @change="$emit('load-housing-funds')">
                        <el-option v-for="month in months" :key="month.value" :label="month.label" :value="month.value"></el-option>
                    </el-select>
                    <el-button type="primary" @click="showHousingDialog()">+ 新增公积金</el-button>
                    <el-button type="success" @click="exportToExcel">导出 Excel</el-button>
                </div>
            </div>
            <el-table :data="housingFunds" style="width: 100%">
                <el-table-column prop="id" label="ID" width="60"></el-table-column>
                <el-table-column prop="employee_name" label="姓名" width="120"></el-table-column>
                <el-table-column prop="dept" label="部门" width="120"></el-table-column>
                <el-table-column prop="base" label="缴费基数" width="100"></el-table-column>
                <el-table-column prop="person" label="个人7%" width="100"></el-table-column>
                <el-table-column prop="company" label="公司7%" width="100"></el-table-column>
                <el-table-column prop="total" label="合计" width="100"></el-table-column>
                <el-table-column label="操作" width="80">
                    <template #default="scope">
                        <el-button size="small" @click="showHousingDialog(scope.row)">编辑</el-button>
                    </template>
                </el-table-column>
            </el-table>
            <div style="margin-top: 20px; text-align: right; padding: 15px; background: #f5f7fa; border-radius: 4px;">
                <span>公积金合计: <strong>¥{{ totalHousingFund.toLocaleString() }}</strong></span>
            </div>
        </div>
        
        <!-- 公积金弹窗 -->
        <el-dialog v-model="housingDialogVisible" :title="editingHousing?.id ? '编辑公积金' : '新增公积金'" width="500px">
            <el-form :model="housingForm" label-width="100px">
                <el-form-item label="员工">
                    <el-select v-model="housingForm.employee_id" placeholder="选择员工">
                        <el-option v-for="emp in employees" :key="emp.id" :label="emp.name" :value="emp.id"></el-option>
                    </el-select>
                </el-form-item>
                <el-form-item label="月份">
                    <el-input v-model="housingForm.year_month"></el-input>
                </el-form-item>
                <el-form-item label="缴费基数">
                    <el-input-number v-model="housingForm.base" :min="0"></el-input-number>
                </el-form-item>
                <div class="form-row">
                    <el-form-item label="个人7%">
                        <el-input-number v-model="housingForm.person" :min="0"></el-input-number>
                    </el-form-item>
                    <el-form-item label="公司7%">
                        <el-input-number v-model="housingForm.company" :min="0"></el-input-number>
                    </el-form-item>
                </div>
            </el-form>
            <template #footer>
                <el-button @click="housingDialogVisible = false">取消</el-button>
                <el-button type="primary" @click="saveHousing">保存</el-button>
            </template>
        </el-dialog>
    `
});