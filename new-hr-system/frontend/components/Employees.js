const { defineComponent, ref } = Vue;

export const Employees = defineComponent({
    props: {
        employees: Array
    },
    emits: ['load-employees'],
    setup(props, { emit }) {
        const employeeDialogVisible = ref(false);
        const editingEmployee = ref(null);
        const employeeForm = ref({
            name: '', id_card: '', dept: '', company: '', position: '',
            base_salary: 0, post_salary: 0
        });
        
        const API = 'http://localhost:8000';
        
        const showEmployeeDialog = (emp = null) => {
            editingEmployee.value = emp;
            employeeForm.value = emp ? {...emp} : {
                name: '', id_card: '', dept: '', company: '', position: '',
                base_salary: 0, post_salary: 0
            };
            employeeDialogVisible.value = true;
        };
        
        const saveEmployee = async () => {
            try {
                if (editingEmployee.value?.id) {
                    await axios.put(`${API}/employees/${editingEmployee.value.id}`, employeeForm.value);
                } else {
                    await axios.post(`${API}/employees`, employeeForm.value);
                }
                employeeDialogVisible.value = false;
                emit('load-employees');
            } catch(e) { console.error(e); }
        };
        
        const deleteEmployee = async (id) => {
            if (confirm('确认删除?')) {
                try {
                    await axios.delete(`${API}/employees/${id}`);
                    emit('load-employees');
                } catch(e) { console.error(e); }
            }
        };
        
        return {
            employeeDialogVisible,
            editingEmployee,
            employeeForm,
            showEmployeeDialog,
            saveEmployee,
            deleteEmployee
        };
    },
    template: `
        <div class="card">
            <div class="table-header">
                <h3>员工列表</h3>
                <el-button type="primary" @click="showEmployeeDialog()">+ 新增员工</el-button>
            </div>
            <el-table :data="employees" style="width: 100%">
                <el-table-column prop="id" label="ID" width="60"></el-table-column>
                <el-table-column prop="name" label="姓名" width="120"></el-table-column>
                <el-table-column prop="id_card" label="身份证" width="180"></el-table-column>
                <el-table-column prop="dept" label="部门" width="120"></el-table-column>
                <el-table-column prop="company" label="公司" width="120"></el-table-column>
                <el-table-column prop="position" label="职位" width="120"></el-table-column>
                <el-table-column prop="base_salary" label="基本工资" width="100"></el-table-column>
                <el-table-column prop="post_salary" label="岗位工资" width="100"></el-table-column>
                <el-table-column prop="status" label="状态" width="80"></el-table-column>
                <el-table-column label="操作" width="120">
                    <template #default="scope">
                        <el-button size="small" @click="showEmployeeDialog(scope.row)">编辑</el-button>
                        <el-button size="small" type="danger" @click="deleteEmployee(scope.row.id)">删除</el-button>
                    </template>
                </el-table-column>
            </el-table>
        </div>
        
        <!-- 员工弹窗 -->
        <el-dialog v-model="employeeDialogVisible" :title="editingEmployee?.id ? '编辑员工' : '新增员工'" width="600px">
            <el-form :model="employeeForm" label-width="100px">
                <el-form-item label="姓名">
                    <el-input v-model="employeeForm.name"></el-input>
                </el-form-item>
                <el-form-item label="身份证">
                    <el-input v-model="employeeForm.id_card"></el-input>
                </el-form-item>
                <el-form-item label="部门">
                    <el-input v-model="employeeForm.dept"></el-input>
                </el-form-item>
                <el-form-item label="公司">
                    <el-input v-model="employeeForm.company"></el-input>
                </el-form-item>
                <el-form-item label="职位">
                    <el-input v-model="employeeForm.position"></el-input>
                </el-form-item>
                <el-form-item label="基本工资">
                    <el-input-number v-model="employeeForm.base_salary" :min="0"></el-input-number>
                </el-form-item>
                <el-form-item label="岗位工资">
                    <el-input-number v-model="employeeForm.post_salary" :min="0"></el-input-number>
                </el-form-item>
            </el-form>
            <template #footer>
                <el-button @click="employeeDialogVisible = false">取消</el-button>
                <el-button type="primary" @click="saveEmployee">保存</el-button>
            </template>
        </el-dialog>
    `
});