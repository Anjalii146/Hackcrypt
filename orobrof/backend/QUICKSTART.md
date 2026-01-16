# 🚀 QUICK START GUIDE - Project Ouroboros

## ✅ Setup Complete!

All dependencies are installed and configured with **Groq API (Mixtral-8x7b)**.

---

## 🎯 Start the System (3 Terminals Required)

### Terminal 1: Start Orchestrator
```powershell
cd d:\ouroboros\agents
python orchestrator.py
```

**Expected output:**
```
🔧 Ouroboros Configuration Loaded:
   Target: http://localhost:3000
   Blockchain: http://localhost:8545
   WebSocket: ws://localhost:8080
   Scan Mode: quick
   Mock Blockchain: false
   LLM Provider: groq
✅ LLM Patcher initialized with Groq mixtral-8x7b-32768
🌐 WebSocket server started on ws://localhost:8080
🐍 Ouroboros System Starting...
⏱️  Cycle interval: 30 seconds
```

---

### Terminal 2: Start Dashboard
```powershell
cd d:\ouroboros\dashboard
npm run dev
```

**Expected output:**
```
   ▲ Next.js 14.0.4
   - Local:        http://localhost:3001

✓ Ready in 2.3s
```

---

### Terminal 3: Monitor Docker (Optional)
```powershell
cd d:\ouroboros
docker-compose logs -f
```

---

## 🌐 Access Points

Open in your browser:

- **🎯 War Room Dashboard**: http://localhost:3001
- **🔴 Target App (Juice Shop)**: http://localhost:3000
- **⛓️ Blockchain Explorer**: (shown in dashboard)

---

## 🎬 What You'll See

1. **Dashboard loads** with empty terminals
2. **After ~5 seconds**: Red Agent starts scanning
3. **SQL Injection found!** - Red terminal fills with logs
4. **Blockchain logs attack** - Purple table shows transaction
5. **Blue Agent analyzes** - Code diff appears
6. **Groq generates patch** - ⚡ Super fast (0.5-1s)
7. **Patch applied** - Blue terminal confirms
8. **Blockchain logs fix** - Second transaction appears
9. **System secured** - Green status
10. **Cycle repeats** - Every 30 seconds

---

## 🔧 Troubleshooting

### Issue: Docker not running
```powershell
docker-compose up -d
```

### Issue: Blockchain connection failed
- Check if Ganache started: `docker ps`
- Or enable mock mode in `.env`: `MOCK_BLOCKCHAIN=true`

### Issue: Dashboard won't connect
- Make sure orchestrator (Terminal 1) is running first
- Check: `http://localhost:8080` should not be in use

### Issue: Groq API error
- Check `.env` has correct `GROQ_API_KEY`
- System will use fallback patches if API fails

---

## ⚡ Groq Speed Advantage

Your system uses **Groq's Mixtral-8x7b** model:

- **Inference time**: 0.5-1 seconds (vs 3-5s for OpenAI)
- **Cost**: ~$0.27/1M tokens (vs ~$10/1M for GPT-4)
- **Quality**: Same excellent security patches

This makes your **live demo much more impressive** - patches appear almost instantly!

---

## 📊 Demo Tips

1. **Start all 3 terminals** before the demo
2. **Share screen** showing the dashboard
3. **Narrate the cycle** as it happens:
   - "Red Agent found SQL injection..."
   - "Logging to blockchain for immutable proof..."
   - "Blue Agent generating patch with Groq AI..."
   - "Code diff shows the fix - parameterized queries..."
   - "Patch logged to blockchain - liability insured!"
4. **Highlight speed**: "This patch took less than 1 second thanks to Groq!"
5. **Show blockchain table**: "Every action is cryptographically verified"

---

## 🎯 Key Talking Points

1. **Autonomous**: No human intervention required
2. **Blockchain**: Immutable audit trail for insurance
3. **Groq AI**: Lightning-fast patch generation
4. **Self-healing**: Continuous security improvement
5. **Supply chain**: Dependency whitelist prevents attacks

---

## 🔥 Ready to Launch!

Your Ouroboros is **fully configured** and **ready to demo**. 

Just open those 3 terminals and watch the magic happen! 🚀

---

## 📝 Configuration Summary

✅ **LLM Provider**: Groq (Mixtral-8x7b-32768)  
✅ **API Key**: Configured in `.env`  
✅ **Target App**: OWASP Juice Shop (port 3000)  
✅ **Blockchain**: Ganache (port 8545)  
✅ **Dashboard**: Next.js (port 3001)  
✅ **WebSocket**: Port 8080  
✅ **Scan Mode**: Quick (demo-friendly)  
✅ **Cycle Interval**: 30 seconds  

---

**Everything is ready. Time to show the world! 🐍**
