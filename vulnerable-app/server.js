/**
 * INTENTIONALLY VULNERABLE WEB APPLICATION
 * FOR SECURITY TESTING ONLY
 * 
 * Contains real vulnerabilities:
 * - SQL Injection
 * - XSS (Reflected & Stored)
 * - Path Traversal
 * - Command Injection
 * - IDOR
 */

const express = require('express');
const bodyParser = require('body-parser');
const sqlite3 = require('sqlite3').verbose();
const path = require('path');
const { exec } = require('child_process');

const app = express();
const PORT = 3000;

// Middleware
app.use(bodyParser.urlencoded({ extended: true }));
app.use(bodyParser.json());
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));

// Initialize SQLite database
const db = new sqlite3.Database(':memory:');
db.serialize(() => {
    db.run(`CREATE TABLE users (
        id INTEGER PRIMARY KEY,
        username TEXT,
        password TEXT,
        email TEXT,
        role TEXT
    )`);

    db.run(`CREATE TABLE products (
        id INTEGER PRIMARY KEY,
        name TEXT,
        price REAL,
        description TEXT
    )`);

    db.run(`CREATE TABLE comments (
        id INTEGER PRIMARY KEY,
        user TEXT,
        message TEXT
    )`);

    // Seed data
    db.run(`INSERT INTO users VALUES (1, 'admin', 'admin123', 'admin@vuln.app', 'admin')`);
    db.run(`INSERT INTO users VALUES (2, 'user', 'password', 'user@vuln.app', 'user')`);
    db.run(`INSERT INTO products VALUES (1, 'Apple Juice', 2.99, 'Fresh apple juice')`);
    db.run(`INSERT INTO products VALUES (2, 'Orange Juice', 3.49, 'Fresh orange juice')`);
});

// Home page
app.get('/', (req, res) => {
    res.send(`
        <html>
        <head><title>Vulnerable Test App</title></head>
        <body>
            <h1>🎯 Vulnerable Test Application</h1>
            <p><strong>WARNING:</strong> This app contains intentional security vulnerabilities!</p>
            <h2>Endpoints:</h2>
            <ul>
                <li><a href="/products/search?q=juice">Product Search (SQL Injection)</a></li>
                <li><a href="/login">Login (Auth Bypass)</a></li>
                <li><a href="/comments">Comments (XSS)</a></li>
                <li><a href="/user/1">User Profile (IDOR)</a></li>
                <li><a href="/files?file=test.txt">File Download (Path Traversal)</a></li>
                <li><a href="/ping?host=127.0.0.1">Ping Utility (Command Injection)</a></li>
            </ul>
        </body>
        </html>
    `);
});

// VULNERABILITY 1: SQL Injection in search
app.get('/products/search', (req, res) => {
    const query = req.query.q;

    // VULNERABLE: Direct string concatenation
    const sql = `SELECT * FROM products WHERE name LIKE '%${query}%'`;

    db.all(sql, [], (err, rows) => {
        if (err) {
            res.status(500).send('Database error: ' + err.message);
        } else {
            res.json({ results: rows, query: query });
        }
    });
});

// VULNERABILITY 2: Authentication Bypass via SQL Injection
app.post('/login', (req, res) => {
    const { username, password } = req.body;

    // VULNERABLE: SQL Injection in login
    const sql = `SELECT * FROM users WHERE username = '${username}' AND password = '${password}'`;

    db.get(sql, [], (err, row) => {
        if (err) {
            res.status(500).json({ error: err.message });
        } else if (row) {
            res.json({ success: true, user: row });
        } else {
            res.json({ success: false, message: 'Invalid credentials' });
        }
    });
});

// VULNERABILITY 3: Reflected XSS
app.get('/search', (req, res) => {
    const searchTerm = req.query.term;

    // VULNERABLE: No sanitization
    res.send(`
        <html>
        <body>
            <h1>Search Results</h1>
            <p>You searched for: ${searchTerm}</p>
            <a href="/">Back</a>
        </body>
        </html>
    `);
});

// VULNERABILITY 4: Stored XSS in comments
app.get('/comments', (req, res) => {
    db.all('SELECT * FROM comments', [], (err, rows) => {
        let html = '<html><body><h1>Comments</h1>';
        if (rows) {
            rows.forEach(comment => {
                // VULNERABLE: No escaping
                html += `<p><strong>${comment.user}:</strong> ${comment.message}</p>`;
            });
        }
        html += `
            <form method="POST" action="/comments">
                <input name="user" placeholder="Name" />
                <input name="message" placeholder="Message" />
                <button type="submit">Post</button>
            </form>
            <a href="/">Back</a>
            </body></html>
        `;
        res.send(html);
    });
});

app.post('/comments', (req, res) => {
    const { user, message } = req.body;

    // VULNERABLE: Storing unsanitized input
    db.run('INSERT INTO comments (user, message) VALUES (?, ?)', [user, message], () => {
        res.redirect('/comments');
    });
});

// VULNERABILITY 5: IDOR (Insecure Direct Object Reference)
app.get('/user/:id', (req, res) => {
    const userId = req.params.id;

    // VULNERABLE: No authorization check
    db.get('SELECT * FROM users WHERE id = ?', [userId], (err, row) => {
        if (row) {
            res.json(row);
        } else {
            res.status(404).json({ error: 'User not found' });
        }
    });
});

// VULNERABILITY 6: Path Traversal
app.get('/files', (req, res) => {
    const filename = req.query.file;

    // VULNERABLE: No path sanitization
    const filePath = path.join(__dirname, 'files', filename);

    res.sendFile(filePath, (err) => {
        if (err) {
            res.status(404).send('File not found');
        }
    });
});

// VULNERABILITY 7: Command Injection
app.get('/ping', (req, res) => {
    const host = req.query.host;

    // VULNERABLE: Command injection
    exec(`ping -n 1 ${host}`, (error, stdout, stderr) => {
        res.send(`<pre>${stdout}\n${stderr}</pre>`);
    });
});

// VULNERABILITY 8: Sensitive Data Exposure
app.get('/debug', (req, res) => {
    // VULNERABLE: Exposing sensitive information
    res.json({
        env: process.env,
        config: {
            database: ':memory:',
            adminPassword: 'admin123'
        }
    });
});

// Start server
app.listen(PORT, () => {
    console.log(`🎯 Vulnerable Target App running on http://localhost:${PORT}`);
    console.log(`⚠️  WARNING: This app contains REAL vulnerabilities!`);
    console.log(`   Use only for testing in isolated environment`);
});
