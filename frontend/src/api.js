const API = "/api";

let token = null;

export function setToken(t) {
    token = t;
}

function authHeaders() {
    return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function login(data) {
    const res = await fetch(`${API}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
    });
    return await res.json();
}

export async function getPosts() {
    const res = await fetch(`${API}/posts`, {
        headers: authHeaders(),
    });
    return await res.json();
}

export async function createPost(post) {
    const res = await fetch(`${API}/posts`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            ...authHeaders(),
        },
        body: JSON.stringify(post),
    });
    return await res.json();
}

export async function publishPost(id) {
    return fetch(`${API}/posts/${id}/publish`, {
        method: "POST",
        headers: authHeaders(),
    });
}

export async function deletePost(id) {
    return fetch(`${API}/posts/${id}`, {
        method: "DELETE",
        headers: authHeaders(),
    });
}
