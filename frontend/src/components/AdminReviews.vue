<template>
  <div class="flagged-wrapper">
    <h2>Flagged Reviews</h2>
    <ul>
      <li v-for="review in flagged" :key="review.id" class="review-item">
        <p class="review-text">{{ review.text }}</p>
        <p class="review-status">
          Appropriate: <span :class="{ yes: review.is_appropriate, no: !review.is_appropriate }">
            {{ review.is_appropriate ? 'Yes' : 'No' }}
          </span> -
          Spam: <span :class="{ yes: !review.is_spam, no: review.is_spam }">
            {{ review.is_spam ? 'Yes' : 'No' }}
          </span>
        </p>
      </li>
    </ul>
  </div>
</template>

<script>
import axios from "axios";

export default {
  data() {
    return {
      flagged: []
    };
  },
  async mounted() {
    const token = localStorage.getItem("token");
    if (!token) {
      console.error("No token found");
      return;
    }

    try {
      const res = await axios.get("http://localhost:8000/api/flagged-reviews/", {
        headers: { Authorization: `Bearer ${token}` }
      });
      this.flagged = res.data;
    } catch (err) {
      console.error("Failed to fetch flagged reviews", err);
    }
  }
};
</script>

<style scoped>
.flagged-wrapper {
  max-width: 800px;
  margin: 50px auto;
  padding: 25px;
  background: #ffffff;
  border-radius: 12px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
  font-family: Arial, Helvetica, sans-serif;
}

h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #2c3e50;
}

ul {
  list-style-type: none;
  padding: 0;
}

.review-item {
  padding: 15px;
  margin-bottom: 15px;
  border: 1px solid #ddd;
  border-radius: 10px;
  background: #f8f9fa;
}

.review-text {
  font-size: 16px;
  margin-bottom: 8px;
  color: #333;
}

.review-status {
  font-size: 14px;
}

.review-status .yes {
  color: #28a745;
  font-weight: bold;
}

.review-status .no {
  color: #dc3545;
  font-weight: bold;
}
</style>
