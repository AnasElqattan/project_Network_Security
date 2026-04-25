let authToken = localStorage.getItem('token');

function showRegister() {
    document.getElementById('registerForm').style.display = 'block';
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('response').style.display = 'none';
    document.getElementById('usersTable').style.display = 'none';
}

function showLogin() {
    document.getElementById('registerForm').style.display = 'none';
    document.getElementById('loginForm').style.display = 'block';
    document.getElementById('response').style.display = 'none';
    document.getElementById('usersTable').style.display = 'none';
}

async function register() {
    const username = document.getElementById('regUsername').value;
    const email = document.getElementById('regEmail').value;
    const password = document.getElementById('regPassword').value;
    
    try {
        const response = await fetch('http://localhost:5000/api/register', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, email, password})
        });
        const data = await response.json();
        const msgDiv = document.getElementById('regMessage');
        if (response.ok) {
            msgDiv.innerHTML = `<div class="success">${data.message}</div>`;
            setTimeout(() => showLogin(), 2000);
        } else {
            msgDiv.innerHTML = `<div class="error">${data.error}</div>`;
        }
    } catch (error) {
        document.getElementById('regMessage').innerHTML = `<div class="error">Network error</div>`;
    }
}

async function login() {
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch('http://localhost:5000/api/login', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({email, password})
        });
        const data = await response.json();
        const msgDiv = document.getElementById('loginMessage');
        if (response.ok) {
            authToken = data.access_token;
            localStorage.setItem('token', authToken);
            localStorage.setItem('user', JSON.stringify(data.user));
            msgDiv.innerHTML = `<div class="success">Welcome ${data.user.username}! Token saved.</div>`;
            showResponse(`Logged in as: ${data.user.username}\nRoles: ${data.user.roles.join(', ')}\nPermissions: ${data.user.permissions.join(', ')}`);
        } else {
            msgDiv.innerHTML = `<div class="error">${data.error}</div>`;
        }
    } catch (error) {
        msgDiv.innerHTML = `<div class="error">Network error</div>`;
    }
}

async function getPublicData() {
    try {
        const response = await fetch('http://localhost:5000/api/public/data');
        const data = await response.json();
        showResponse(JSON.stringify(data, null, 2));
    } catch (error) {
        showResponse('Error fetching public data');
    }
}

async function getUserData() {
    if (!authToken) {
        showResponse('Please login first');
        return;
    }
    try {
        const response = await fetch('http://localhost:5000/api/user/data', {
            headers: {'Authorization': `Bearer ${authToken}`}
        });
        const data = await response.json();
        if (response.ok) {
            showResponse(JSON.stringify(data, null, 2));
        } else {
            showResponse(`Error: ${data.error}`);
        }
    } catch (error) {
        showResponse('Network error');
    }
}

async function getAdminData() {
    if (!authToken) {
        showResponse('Please login first');
        return;
    }
    try {
        const response = await fetch('http://localhost:5000/api/admin/data', {
            headers: {'Authorization': `Bearer ${authToken}`}
        });
        const data = await response.json();
        if (response.ok) {
            showResponse(JSON.stringify(data, null, 2));
        } else {
            showResponse(`Error: ${data.error}`);
        }
    } catch (error) {
        showResponse('Network error');
    }
}

async function getAllUsers() {
    if (!authToken) {
        showResponse('Please login first');
        return;
    }
    try {
        const response = await fetch('http://localhost:5000/api/admin/users', {
            headers: {'Authorization': `Bearer ${authToken}`}
        });
        const data = await response.json();
        if (response.ok) {
            displayUsers(data);
        } else {
            showResponse(`Error: ${data.error}`);
        }
    } catch (error) {
        showResponse('Network error');
    }
}

function displayUsers(users) {
    document.getElementById('registerForm').style.display = 'none';
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('response').style.display = 'none';
    document.getElementById('usersTable').style.display = 'block';
    
    let html = '<table><tr><th>Username</th><th>Email</th><th>Roles</th><th>Permissions</th></tr>';
    users.forEach(user => {
        html += `<tr>
                    <td>${user.username}</td>
                    <td>${user.email}</td>
                    <td>${user.roles.join(', ')}</td>
                    <td>${user.permissions.join(', ')}</td>
                </tr>`;
    });
    html += '</table>';
    document.getElementById('usersList').innerHTML = html;
}

function showResponse(content) {
    document.getElementById('registerForm').style.display = 'none';
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('usersTable').style.display = 'none';
    document.getElementById('response').style.display = 'block';
    document.getElementById('responseContent').innerHTML = content;
}

function logout() {
    authToken = null;
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    showResponse('Logged out successfully');
}

if (authToken) {
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    showResponse(`Already logged in as: ${user.username || 'Unknown'}`);
}