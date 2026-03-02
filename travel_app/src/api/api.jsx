import axios from "axios";
const API_URL = "http://127.0.0.1:8000";

export async function askQuestion(data) {
    return axios.post(`${API_URL}/ask`, data);
}