<template>
  <div class="login-wrapper">
    <div class="login-container">
      <h2>Login to submit a review</h2>

      <form @submit.prevent="login">
        <div class="form-group">
          <input
            v-model="username"
            type="text"
            placeholder="Username"
            required
            autocomplete="username"
          />
        </div>

        <div class="form-group">
          <input
            v-model="password"
            type="password"
            placeholder="Password"
            required
            autocomplete="current-password"
          />
        </div>

        <button type="submit" :disabled="loading">
          {{ loading ? 'Logging in...' : 'Login' }}
        </button>
      </form>

      <p v-if="error" class="error">{{ error }}</p>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'Login',

  data() {
    return {
      username: '',
      password: '',
      error: '',
      loading: false
    }
  },

  methods: {
    async login() {
      this.loading = true
      this.error = ''

      try {
        const response = await axios.post(
          'http://localhost:8000/api/token/',
          {
            username: this.username,
            password: this.password
          }
        )

        // store access token
        localStorage.setItem('token', response.data.access)

        // redirect to submit page
        this.$router.push('/submit')
      } catch (err) {
        console.error('Full error:', err)

        if (err.message && err.message.includes('Network Error')) {
          this.error =
            'Network Error: Frontend cannot connect to backend. Check CORS and make sure Django is running on port 8000.'
        } else if (err.response) {
          this.error = err.response.data.detail || 'Invalid credentials'
        } else {
          this.error = 'Unknown error. Please try again.'
        }
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.login-wrapper {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #42b983, #2c3e50);
  font-family: Arial, Helvetica, sans-serif;
}

.login-container {
  width: 100%;
  max-width: 380px;
  padding: 40px 35px;
  background: #ffffff;
  border-radius: 14px;
  box-shadow: 0 15px 40px rgba(0, 0, 0, 0.2);
  text-align: center;
}

h2 {
  margin-bottom: 30px;
  color: #2c3e50;
}

.form-group {
  margin-bottom: 18px;
}

input {
  width: 100%;
  padding: 14px 16px;
  border: 1px solid #ddd;
  border-radius: 10px;
  font-size: 15px;
}

input:focus {
  outline: none;
  border-color: #42b983;
  box-shadow: 0 0 0 3px rgba(66, 185, 131, 0.15);
}

button {
  width: 100%;
  padding: 14px;
  margin-top: 10px;
  background: #42b983;
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
}

button:disabled {
  background: #aaa;
  cursor: not-allowed;
}

.error {
  margin-top: 20px;
  color: #dc3545;
  font-size: 14px;
  font-weight: bold;
}
</style>
