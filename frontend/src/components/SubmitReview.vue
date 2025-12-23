<template>
  <div class="page-wrapper">
    <div class="submit">
      <h2>Write a Review</h2>

      <form @submit.prevent="submitReview">
        <textarea
          v-model="text"
          placeholder="Write your review here..."
          rows="6"
          required
        ></textarea>

        <button type="submit" :disabled="loading">
          {{ loading ? 'Analyzing...' : 'Submit for moderation' }}
        </button>
      </form>

      <div v-if="result" class="result">
        <h3>Moderation Result:</h3>

        <p
          :class="{
            appropriate: result.is_appropriate,
            inappropriate: !result.is_appropriate
          }"
        >
          Content:
          {{ result.is_appropriate ? 'Appropriate' : 'Inappropriate' }}
        </p>

        <p :class="{ spam: result.is_spam }">
          Spam: {{ result.is_spam ? 'Yes' : 'No' }}
        </p>
      </div>

      <div class="buttons">
        <button @click="$router.push('/admin')" class="admin-btn">
          Go to Admin Panel
        </button>
        <button @click="logout" class="logout">
          Logout
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  data() {
    return {
      text: '',
      result: null,
      loading: false
    }
  },
  methods: {
    async submitReview() {
      if (!this.text.trim()) return

      this.loading = true
      this.result = null

      const token = localStorage.getItem('token')
      if (!token) {
        alert('You are not logged in. Redirecting to login page.')
        this.$router.push('/')
        this.loading = false
        return
      }

      try {
        const response = await axios.post(
          'http://localhost:8000/api/submit-review/',
          { text: this.text },
          {
            headers: {
              Authorization: `Bearer ${token}`
            }
          }
        )
        this.result = response.data
        this.text = '' // Clear textarea after successful submit
      } catch (err) {
        console.error('Submit error:', err)
        if (err.response && err.response.status === 401) {
          alert('Token expired or invalid. Please login again.')
          localStorage.removeItem('token')
          this.$router.push('/')
        } else {
          alert('Error while submitting the review. Please try again.')
        }
      } finally {
        this.loading = false
      }
    },
    logout() {
      localStorage.removeItem('token')
      this.$router.push('/')
    }
  }
}
</script>

<style scoped>
.page-wrapper {
  min-height: 100vh;
  background: #f4f6f8;
  display: flex;
  align-items: center;
  justify-content: center;
}

.submit {
  width: 100%;
  max-width: 600px;
  padding: 35px;
  background: white;
  border-radius: 14px;
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.12);
}

h2 {
  text-align: center;
  margin-bottom: 25px;
  color: #2c3e50;
}

textarea {
  width: 100%;
  padding: 15px;
  border-radius: 10px;
  border: 1px solid #ddd;
  font-size: 15px;
  resize: none;
}

textarea:focus {
  outline: none;
  border-color: #42b983;
  box-shadow: 0 0 0 3px rgba(66, 185, 131, 0.15);
}

button {
  width: 100%;
  margin-top: 20px;
  padding: 14px;
  background: #42b983;
  border: none;
  border-radius: 10px;
  font-size: 16px;
  color: white;
  font-weight: bold;
  cursor: pointer;
}

button:hover {
  background: #369e70;
}

button:disabled {
  background: #aaa;
  cursor: not-allowed;
}

.result {
  margin-top: 30px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 10px;
}

.appropriate {
  color: #28a745;
  font-weight: bold;
}

.inappropriate,
.spam {
  color: #dc3545;
  font-weight: bold;
}

.buttons {
  margin-top: 30px;
  display: flex;
  gap: 10px;
}

.admin-btn {
  background: #007bff;
}

.logout {
  background: #dc3545;
}
</style>
