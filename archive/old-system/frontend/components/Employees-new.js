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
            name: '', id_card: '', contact: '', dept: '', company: '', position: '',
            base_salary: 0, allowances: 0, total_salary: 0, entry_date: '', leave_date: '', status: '在职'
        });
        
        const API = 'http://localhost:8000';
        
        const showEmployeeDialog = (emp = null) => {
            editingEmployee.value = emp;
            employeeForm.value = emp ? {...emp} : {
                name: '', id_card: '', contact: '', dept: '', company: '', position: '',
                base_salary: 0, allowances: 0, total_salary: 0, entry_date: '', leave_date: '', status: '在职'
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
            if (confirm('确定要删除该员工吗？此操作不可恢复。')) {
                try {
                    await axios.delete(`${API}/employees/${id}`);
                    emit('load-employees');
                } catch(e) { console.error(e); }
            }
        };
        
        const getStatusBadgeClass = (status) => {
            switch(status) {
                case '在职': return 'badge-success';
                case '离职': return 'badge-danger';
                case '试用期': return 'badge-warning';
                default: return 'badge-primary';
            }
        };
        
        return {
            employeeDialogVisible,
            editingEmployee,
            employeeForm,
            showEmployeeDialog,
            saveEmployee,
            deleteEmployee,
            getStatusBadgeClass
        };
    },
    template: `
        <div class="card">
            <div class="card-header">
                <div>
                    <div class="card-title">员工花名册</div>
                    <div class="card-subtitle">管理公司所有员工信息</div>
                </div>
                <div class="page-actions">
                    <button class="btn btn-primary" @click="showEmployeeDialog()">
                        <span>+</span> 新增员工
                    </button>
                </div>
            </div>
            <div class="card-body" style="padding: 0;">
                <div class="table-container">
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>员工信息</th>
                                <th>部门/公司</th>
                                <th>职位</th>
                                <th>联系方式</th>
                                <th>入职日期</th>
                                <th>基本工资</th>
                                <th>状态</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="employee in employees" :key="employee.id">
                                <td>
                                    <div style="display: flex; align-items: center; gap: 12px;">
                                        <div style="width: 40px; height: 40px; border-radius: 50%; background: linear-gradient(135deg, var(--primary-400) 0%, var(--primary-600) 100%); display: flex; align-items: center; justify-content: center; color: white; font-weight: 600; font-size: 14px;">
                                            {{ employee.name.charAt(0) }}
                                        </div>
                                        <div>
                                            <div style="font-weight: 600; color: var(--gray-900);">{{ employee.name }}</div>
                                            <div style="font-size: 12px; color: var(--gray-500);">ID: {{ employee.id }}</div>
                                        </div>
                                    </div>
                                </td>
                                <td>
                                    <div style="font-weight: 500;">{{ employee.dept || '-' }}</div>
                                    <div style="font-size: 12px; color: var(--gray-500);">{{ employee.company || '-' }}</div>
                                </td>
                                <td>
                                    <span class="badge badge-primary">{{ employee.position || '-' }}</span>
                                </td>
                                <td>
                                    <div style="font-size: 13px;">{{ employee.contact || '-' }}</div>
                                    <div style="font-size: 12px; color: var(--gray-500);">{{ employee.id_card || '-' }}</div>
                                </td>
                                <td>
                                    <div style="font-weight: 500;">{{ employee.entry_date || '-' }}</div>
                                    <div v-if="employee.leave_date" style="font-size: 12px; color: var(--danger-500);">离职: {{ employee.leave_date }}</div>
                                </td>
                                <td>
                                    <div style="font-weight: 600; color: var(--primary-600);">¥{{ employee.base_salary?.toLocaleString() || 0 }}</div>
                                    <div style="font-size: 12px; color: var(--gray-500);">总额: ¥{{ employee.total_salary?.toLocaleString() || 0 }}</div>
                                </td>
                                <td>
                                    <span :class="['badge', getStatusBadgeClass(employee.status)]">{{ employee.status || '在职' }}</span>
                                </td>
                                <td>
                                    <div style="display: flex; gap: 8px;">
                                        <button class="btn btn-sm" @click="showEmployeeDialog(employee)" style="background: var(--primary-50); color: var(--primary-600);">编辑</button>
                                        <button class="btn btn-sm" @click="deleteEmployee(employee.id)" style="background: var(--danger-50); color: var(--danger-600);">删除</button>
                                    </div>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
        
        <!-- 员工弹窗 -->
        <div v-if="employeeDialogVisible" class="modal-overlay" @click.self="employeeDialogVisible = false">
            <div class="modal-container">
                <div class="modal-header">
                    <div>
                        <h3 class="modal-title">{{ editingEmployee?.id ? '编辑员工' : '新增员工' }}</h3>
                        <p class="modal-subtitle">填写员工基本信息和薪资设置</p>
                    </div>
                    <button class="modal-close" @click="employeeDialogVisible = false">&times;</button>
                </div>
                
                <div class="modal-body">
                    <!-- 基本信息 -->
                    <div class="section-divider" style="margin-top: 0; padding-top: 0; border-top: none;">
                        <h4 class="section-title">👤 基本信息</h4>
                    </div>
                    
                    <div class="form-grid">
                        <div class="form-group">
                            <label class="form-label">姓名 <span style="color: var(--danger-500);">*</span></label>
                            <input type="text" v-model="employeeForm.name" placeholder="请输入员工姓名" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">身份证号</label>
                            <input type="text" v-model="employeeForm.id_card" placeholder="请输入身份证号" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">联系电话</label>
                            <input type="text" v-model="employeeForm.contact" placeholder="请输入联系电话" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">所属公司</label>
                            <input type="text" v-model="employeeForm.company" placeholder="请输入所属公司" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">部门</label>
                            <input type="text" v-model="employeeForm.dept" placeholder="请输入部门" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">职位</label>
                            <input type="text" v-model="employeeForm.position" placeholder="请输入职位" class="form-input">
                        </div>
                    </div>
                    
                    <!-- 在职信息 -->
                    <div class="section-divider">
                        <h4 class="section-title">📅 在职信息</h4>
                    </div>
                    
                    <div class="form-grid">
                        <div class="form-group">
                            <label class="form-label">入职日期</label>
                            <input type="date" v-model="employeeForm.entry_date" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">离职日期</label>
                            <input type="date" v-model="employeeForm.leave_date" class="form-input">
                            <span class="form-hint">在职员工无需填写</span>
                        </div>
                        <div class="form-group">
                            <label class="form-label">员工状态</label>
                            <select v-model="employeeForm.status" class="form-select">
                                <option value="在职">在职</option>
                                <option value="试用期">试用期</option>
                                <option value="离职">离职</option>
                            </select>
                        </div>
                    </div>
                    
                    <!-- 薪资设置 -->
                    <div class="section-divider">
                        <h4 class="section-title">💵 薪资设置</h4>
                    </div>
                    
                    <div class="form-grid">
                        <div class="form-group">
                            <label class="form-label">基本工资 <span style="color: var(--danger-500);">*</span></label>
                            <input type="number" v-model="employeeForm.base_salary" min="0" placeholder="0" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">各项津贴</label>
                            <input type="number" v-model="employeeForm.allowances" min="0" placeholder="0" class="form-input">
                        </div>
                        <div class="form-group">
                            <label class="form-label">薪金总额</label>
                            <input type="number" v-model="employeeForm.total_salary" min="0" placeholder="0" class="form-input">
                            <span class="form-hint">留空将自动计算</span>
                        </div>
                    </div>
                </div>
                
                <div class="modal-footer">
                    <button class="btn btn-secondary" @click="employeeDialogVisible = false">取消</button>
                    <button class="btn btn-primary" @click="saveEmployee">{{ editingEmployee?.id ? '保存修改' : '创建员工' }}</button>
                </div>
            </div>
        </div>
    `
});
