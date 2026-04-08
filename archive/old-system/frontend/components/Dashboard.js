const { defineComponent, computed } = Vue;

export const Dashboard = defineComponent({
    props: {
        stats: Object,
        employees: Array,
        salaries: Array,
        currentMonth: String
    },
    setup(props) {
        return {
            props
        };
    },
    template: `
        <div>
            <div class="stat-grid">
                <div class="stat-card">
                    <div class="label">本月支出</div>
                    <div class="value">¥{{ stats.totalNet?.toLocaleString() || 0 }}</div>
                </div>
                <div class="stat-card">
                    <div class="label">在职人数</div>
                    <div class="value">{{ employees.length }}</div>
                </div>
                <div class="stat-card">
                    <div class="label">应发工资</div>
                    <div class="value">¥{{ stats.totalGross?.toLocaleString() || 0 }}</div>
                </div>
                <div class="stat-card">
                    <div class="label">员工数</div>
                    <div class="value">{{ salaries.length }}</div>
                </div>
            </div>
            
            <div class="card">
                <h3>薪资汇总 - {{ currentMonth }}</h3>
                <el-table :data="salaries" style="width: 100%; margin-top: 15px;">
                    <el-table-column prop="employee_name" label="姓名" width="120"></el-table-column>
                    <el-table-column prop="dept" label="部门" width="120"></el-table-column>
                    <el-table-column prop="base_salary" label="基本工资" width="100"></el-table-column>
                    <el-table-column prop="post_salary" label="岗位工资" width="100"></el-table-column>
                    <el-table-column prop="performance" label="绩效" width="80"></el-table-column>
                    <el-table-column prop="commission" label="提成" width="80"></el-table-column>
                    <el-table-column prop="gross_salary" label="应发工资" width="100"></el-table-column>
                    <el-table-column prop="social_insurance" label="社保" width="80"></el-table-column>
                    <el-table-column prop="housing_fund" label="公积金" width="80"></el-table-column>
                    <el-table-column prop="tax" label="个税" width="80"></el-table-column>
                    <el-table-column prop="net_salary" label="实发工资" width="100"></el-table-column>
                </el-table>
            </div>
        </div>
    `
});