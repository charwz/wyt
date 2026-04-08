const { defineComponent, ref, computed } = Vue;

export const Social = defineComponent({
    props: {
        socialInsurances: Array,
        employees: Array,
        currentMonth: String
    },
    emits: ['load-social-insurances'],
    setup(props, { emit }) {
        const socialDialogVisible = ref(false);
        const editingSocial = ref(null);
        const socialForm = ref({
            employee_id: null, year_month: props.currentMonth,
            base: 0, pension_company: 0, medical_company: 0, medical_extra_company: 0,
            unemployment_company: 0, work_injury_company: 0, company_total: 0,
            pension_person: 0, medical_person: 0, unemployment_person: 0, person_total: 0
        });
        
        const API = 'http://localhost:8000';
        
        const totalSocialCompany = computed(() => props.socialInsurances.reduce((sum, s) => sum + (s.company_total || 0), 0));
        const totalSocialPerson = computed(() => props.socialInsurances.reduce((sum, s) => sum + (s.person_total || 0), 0));
        
        const showSocialDialog = (soc = null) => {
            editingSocial.value = soc;
            socialForm.value = soc ? {...soc} : {
                employee_id: null, year_month: props.currentMonth,
                base: 0, pension_company: 0, medical_company: 0, medical_extra_company: 0,
                unemployment_company: 0, work_injury_company: 0, company_total: 0,
                pension_person: 0, medical_person: 0, unemployment_person: 0, person_total: 0
            };
            socialDialogVisible.value = true;
        };
        
        const saveSocial = async () => {
            try {
                await axios.post(`${API}/social-insurances`, socialForm.value);
                socialDialogVisible.value = false;
                emit('load-social-insurances');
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
            const exportData = props.socialInsurances.map(item => ({
                'ID': item.id,
                '姓名': item.employee_name,
                '部门': item.dept,
                '缴费基数': item.base,
                '养老(公司)': item.pension_company,
                '医疗(公司)': item.medical_company,
                '附加医疗(公司)': item.medical_extra_company,
                '失业(公司)': item.unemployment_company,
                '工伤(公司)': item.work_injury_company,
                '公司合计': item.company_total,
                '养老(个人)': item.pension_person,
                '医疗(个人)': item.medical_person,
                '失业(个人)': item.unemployment_person,
                '个人合计': item.person_total
            }));
            
            // 创建工作簿
            const wb = XLSX.utils.book_new();
            const ws = XLSX.utils.json_to_sheet(exportData);
            
            // 添加工作表到工作簿
            XLSX.utils.book_append_sheet(wb, ws, '社保明细');
            
            // 导出文件
            XLSX.writeFile(wb, `社保明细_${props.currentMonth}.xlsx`);
        };
        
        return {
            socialDialogVisible,
            editingSocial,
            socialForm,
            totalSocialCompany,
            totalSocialPerson,
            showSocialDialog,
            saveSocial,
            months,
            exportToExcel
        };
    },
    template: `
        <div class="card">
            <div class="table-header">
                <h3>社保明细 - {{ currentMonth }}</h3>
                <div>
                    <el-select v-model="currentMonth" placeholder="选择月份" @change="$emit('load-social-insurances')">
                        <el-option v-for="month in months" :key="month.value" :label="month.label" :value="month.value"></el-option>
                    </el-select>
                    <el-button type="primary" @click="showSocialDialog()">+ 新增社保</el-button>
                    <el-button type="success" @click="exportToExcel">导出 Excel</el-button>
                </div>
            </div>
            <el-table :data="socialInsurances" style="width: 100%">
                <el-table-column prop="id" label="ID" width="60"></el-table-column>
                <el-table-column prop="employee_name" label="姓名" width="120"></el-table-column>
                <el-table-column prop="dept" label="部门" width="120"></el-table-column>
                <el-table-column prop="base" label="缴费基数" width="100"></el-table-column>
                <el-table-column prop="pension_company" label="养老(公司)" width="100"></el-table-column>
                <el-table-column prop="medical_company" label="医疗(公司)" width="100"></el-table-column>
                <el-table-column prop="unemployment_company" label="失业(公司)" width="100"></el-table-column>
                <el-table-column prop="company_total" label="公司合计" width="100"></el-table-column>
                <el-table-column prop="pension_person" label="养老(个人)" width="100"></el-table-column>
                <el-table-column prop="person_total" label="个人合计" width="100"></el-table-column>
                <el-table-column label="操作" width="80">
                    <template #default="scope">
                        <el-button size="small" @click="showSocialDialog(scope.row)">编辑</el-button>
                    </template>
                </el-table-column>
            </el-table>
            <div style="margin-top: 20px; text-align: right; padding: 15px; background: #f5f7fa; border-radius: 4px;">
                <span style="margin-right: 20px;">公司合计: <strong>¥{{ totalSocialCompany.toLocaleString() }}</strong></span>
                <span>个人合计: <strong>¥{{ totalSocialPerson.toLocaleString() }}</strong></span>
            </div>
        </div>
        
        <!-- 社保弹窗 -->
        <el-dialog v-model="socialDialogVisible" :title="editingSocial?.id ? '编辑社保' : '新增社保'" width="700px">
            <el-form :model="socialForm" label-width="110px">
                <el-form-item label="员工">
                    <el-select v-model="socialForm.employee_id" placeholder="选择员工">
                        <el-option v-for="emp in employees" :key="emp.id" :label="emp.name" :value="emp.id"></el-option>
                    </el-select>
                </el-form-item>
                <el-form-item label="月份">
                    <el-input v-model="socialForm.year_month"></el-input>
                </el-form-item>
                <el-form-item label="缴费基数">
                    <el-input-number v-model="socialForm.base" :min="0"></el-input-number>
                </el-form-item>
                <div class="form-section">
                    <div class="form-section-title">公司部分 (基数×比例)</div>
                    <div class="form-row">
                        <el-form-item label="养老16%">
                            <el-input-number v-model="socialForm.pension_company" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="医疗8.5%">
                            <el-input-number v-model="socialForm.medical_company" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="附加医疗1.5%">
                            <el-input-number v-model="socialForm.medical_extra_company" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="失业0.5%">
                            <el-input-number v-model="socialForm.unemployment_company" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="工伤0.256%">
                            <el-input-number v-model="socialForm.work_injury_company" :min="0"></el-input-number>
                        </el-form-item>
                    </div>
                </div>
                <div class="form-section">
                    <div class="form-section-title">个人部分</div>
                    <div class="form-row">
                        <el-form-item label="养老8%">
                            <el-input-number v-model="socialForm.pension_person" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="医疗2%">
                            <el-input-number v-model="socialForm.medical_person" :min="0"></el-input-number>
                        </el-form-item>
                        <el-form-item label="失业0.5%">
                            <el-input-number v-model="socialForm.unemployment_person" :min="0"></el-input-number>
                        </el-form-item>
                    </div>
                </div>
            </el-form>
            <template #footer>
                <el-button @click="socialDialogVisible = false">取消</el-button>
                <el-button type="primary" @click="saveSocial">保存</el-button>
            </template>
        </el-dialog>
    `
});