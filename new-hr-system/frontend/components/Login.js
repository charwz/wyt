const { defineComponent, ref } = Vue;

export const Login = defineComponent({
    emits: ['login-success'],
    setup(props, { emit }) {
        const username = ref('');
        const password = ref('');
        const loading = ref(false);
        const error = ref('');
        
        const API = 'http://localhost:8000';
        
        const handleLogin = async () => {
            loading.value = true;
            error.value = '';
            try {
                const response = await axios.post(`${API}/token`, 
                    `username=${username.value}&password=${password.value}`,
                    {
                        headers: {
                            'Content-Type': 'application/x-www-form-urlencoded'
                        }
                    }
                );
                const { access_token } = response.data;
                localStorage.setItem('token', access_token);
                emit('login-success');
            } catch (err) {
                error.value = '登录失败，请检查用户名和密码';
                console.error(err);
            } finally {
                loading.value = false;
            }
        };
        
        return {
            username,
            password,
            loading,
            error,
            handleLogin
        };
    },
    template: `
        <div style="max-width: 400px; margin: 100px auto; padding: 30px; background: white; border-radius: 8px; box-shadow: 0 2px 12px rgba(0,0,0,0.1);">
            <h2 style="text-align: center; margin-bottom: 30px;">HR 薪资管理系统</h2>
            <div style="margin-bottom: 20px;">
                <label style="display: block; margin-bottom: 5px;">用户名</label>
                <input type="text" v-model="username" placeholder="请输入用户名" style="width: 100%; padding: 10px; border: 1px solid #dcdfe6; border-radius: 4px;">
            </div>
            <div style="margin-bottom: 20px;">
                <label style="display: block; margin-bottom: 5px;">密码</label>
                <input type="password" v-model="password" placeholder="请输入密码" style="width: 100%; padding: 10px; border: 1px solid #dcdfe6; border-radius: 4px;">
            </div>
            <div style="margin-bottom: 20px;">
                <button 
                    @click="handleLogin" 
                    :disabled="loading"
                    style="width: 100%; padding: 10px; background: #409eff; color: white; border: none; border-radius: 4px; cursor: pointer;"
                >
                    {{ loading ? '登录中...' : '登录' }}
                </button>
            </div>
            <div v-if="error" style="color: #f56c6c; margin-bottom: 20px;">
                {{ error }}
            </div>
            <div style="text-align: center; margin-top: 20px;">
                <p>默认账号：admin</p>
                <p>默认密码：admin123</p>
            </div>
        </div>
    `
});