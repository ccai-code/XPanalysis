from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import json
import webbrowser
import threading
import time

app = Flask(__name__)
CORS(app)

# DeepSeek API Key
DEEPSEEK_API_KEY = "sk-d7208f11e4a3415c8b6c111f26bdb0f3"


def fetch_douyin_hotlist():
    """获取真实抖音热榜"""
    try:
        resp = requests.get("https://uapis.cn/api/v1/misc/hotboard?type=douyin", timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            items = data.get("list", [])
            result = []
            for i, item in enumerate(items, 1):
                result.append({
                    "rank": i,
                    "title": item.get("title", ""),
                    "hot": str(item.get("hot_value", ""))
                })
            if result:
                print(f"✅ 获取到 {len(result)} 条热榜数据")
                return result
    except Exception as e:
        print(f"主API失败: {e}")

    try:
        resp = requests.get("https://api.vvhan.com/api/hotlist/douyinHot", timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("success"):
                items = data.get("data", [])
                result = []
                for i, item in enumerate(items, 1):
                    result.append({
                        "rank": i,
                        "title": item.get("title", ""),
                        "hot": str(item.get("hot", ""))
                    })
                print(f"✅ 备用API获取到 {len(result)} 条热榜数据")
                return result
    except Exception as e:
        print(f"备用API失败: {e}")

    print("❌ 所有API均失败")
    return None


def ai_analyze(hotlist):
    """调用DeepSeek AI分析"""
    if not hotlist:
        return None

    hot_topics = hotlist[:30]

    system_prompt = """你是一位专业的绣品行业趋势预测专家，擅长将流行文化与刺绣产品设计相结合。"""

    user_prompt = f"""请分析以下抖音热榜内容，预测哪些热点可以与绣片（刺绣贴片）产品结合，并给出具体建议。

当前热榜数据（排名-标题-热度）：
{json.dumps(hot_topics, ensure_ascii=False, indent=2)}

请按以下格式输出分析结果：

## 🎯 热点识别与筛选
- 列出适合转化为绣片的3-5个热点及理由

## 📌 绣片结合创意
- 针对每个热点的具体图案设计建议
- 建议的风格（国风/可爱/搞怪/励志等）
- 应用场景（衣服/包包/帽子/家居等）

## ⭐ 爆款潜力预测
- 各类型绣片的爆款潜力（高/中/低）
- 建议抓住的时间窗口

## 💰 销售策略建议
- 定价建议
- 目标客群
- 推广渠道（抖音直播/短视频种草等）

## 💡 特别洞察
- 是否有跨界或季节性机会

请用中文输出，内容要具体可执行。"""

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
    }

    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.8,
        "max_tokens": 3000
    }

    try:
        print("🤖 正在调用 DeepSeek AI 分析...")
        resp = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            json=payload,
            headers=headers,
            timeout=60
        )
        if resp.status_code == 200:
            result = resp.json()
            analysis = result["choices"][0]["message"]["content"]
            print("✅ AI 分析完成")
            return analysis
        else:
            print(f"❌ API 错误: {resp.status_code}")
            return None
    except Exception as e:
        print(f"❌ AI 分析失败: {e}")
        return None


@app.route('/api/hotlist', methods=['GET'])
def get_hotlist():
    hotlist = fetch_douyin_hotlist()
    if hotlist:
        return jsonify({"success": True, "hotlist": hotlist})
    return jsonify({"success": False, "error": "获取热榜失败"})


@app.route('/api/analyze', methods=['POST'])
def analyze():
    data = request.json
    hotlist = data.get('hotlist')
    if not hotlist:
        return jsonify({"success": False, "error": "缺少热榜数据"})
    analysis = ai_analyze(hotlist)
    if analysis:
        return jsonify({"success": True, "analysis": analysis})
    return jsonify({"success": False, "error": "AI分析失败"})


@app.route('/')
def index():
    # 返回嵌入的前端HTML
    return '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
    <title>绣片智造 | AI趋势预测系统</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,300;14..32,400;14..32,500;14..32,600;14..32,700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Inter', -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif;
            background: #f5f0e8;
            background-image: radial-gradient(circle at 10% 20%, rgba(210,180,140,0.08) 0%, rgba(188,143,143,0.05) 100%);
            min-height: 100vh;
            color: #2c2418;
        }
        body::before {
            content: '';
            position: fixed;
            top: 0; left: 0;
            width: 100%; height: 100%;
            background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="%23d4b896" opacity="0.03"><path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/></svg>');
            background-repeat: repeat;
            background-size: 40px;
            pointer-events: none;
            z-index: 0;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 24px;
            position: relative;
            z-index: 1;
            display: flex;
            flex-direction: column;
            min-height: 100vh;
        }
        .header { text-align: center; margin-bottom: 40px; }
        .header-badge {
            display: inline-block;
            background: linear-gradient(135deg, #c9a87b, #b8956a);
            color: white;
            padding: 6px 16px;
            border-radius: 40px;
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 1px;
            margin-bottom: 20px;
        }
        .header h1 {
            font-size: 3rem;
            font-weight: 700;
            background: linear-gradient(135deg, #3a2c1f, #8b6b4d, #c9a87b);
            background-size: 200% 200%;
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
            margin-bottom: 12px;
            animation: gradientShift 8s ease infinite;
        }
        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        .header p { color: #6b5a48; font-size: 1rem; }
        .header-icon { font-size: 2.5rem; margin-bottom: 8px; }
        .control-bar {
            background: rgba(255,255,255,0.85);
            backdrop-filter: blur(20px);
            border-radius: 60px;
            padding: 12px 24px;
            margin-bottom: 32px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.06);
            border: 1px solid rgba(255,255,255,0.5);
        }
        .control-group {
            display: flex;
            gap: 16px;
            flex-wrap: wrap;
            align-items: center;
        }
        .btn {
            padding: 12px 28px;
            border: none;
            border-radius: 40px;
            font-size: 0.9rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.25s ease;
            display: inline-flex;
            align-items: center;
            gap: 10px;
            font-family: inherit;
        }
        .btn-primary {
            background: linear-gradient(135deg, #2c2418, #4a3724);
            color: white;
            box-shadow: 0 4px 12px rgba(44,36,24,0.2);
        }
        .btn-primary:hover { transform: translateY(-2px); background: linear-gradient(135deg, #3a2c1f, #5c4530); }
        .btn-secondary {
            background: rgba(255,255,255,0.9);
            color: #4a3724;
            border: 1px solid #e0d5c8;
        }
        .btn-secondary:hover { background: white; border-color: #c9a87b; transform: translateY(-2px); }
        .status {
            margin-left: auto;
            padding: 8px 20px;
            border-radius: 40px;
            font-size: 0.8rem;
            font-weight: 500;
            display: flex;
            align-items: center;
            gap: 8px;
            background: rgba(255,255,255,0.8);
        }
        .status.loading { background: #fff8e7; color: #b8860b; }
        .status.success { background: #e8f5e9; color: #2e7d32; }
        .status.error { background: #ffebee; color: #c62828; }
        .upload-area {
            border: 2px dashed #d4c5b0;
            border-radius: 24px;
            padding: 24px;
            text-align: center;
            margin-top: 16px;
            background: rgba(255,255,255,0.6);
            backdrop-filter: blur(8px);
            cursor: pointer;
            display: none;
        }
        .upload-area:hover { border-color: #c9a87b; background: rgba(255,255,255,0.8); }
        .two-columns {
            display: grid;
            grid-template-columns: 1fr 1.2fr;
            gap: 28px;
            margin-bottom: 40px;
        }
        @media (max-width: 900px) {
            .two-columns { grid-template-columns: 1fr; }
            .control-group { flex-direction: column; align-items: stretch; }
            .status { margin-left: 0; justify-content: center; }
            .btn { justify-content: center; }
        }
        .card {
            background: rgba(255,255,255,0.92);
            backdrop-filter: blur(10px);
            border-radius: 28px;
            overflow: hidden;
            box-shadow: 0 20px 40px -12px rgba(0,0,0,0.08);
            transition: transform 0.3s ease;
            border: 1px solid rgba(255,255,255,0.6);
        }
        .card:hover { transform: translateY(-3px); }
        .card-header {
            padding: 20px 28px;
            background: rgba(255,255,255,0.7);
            border-bottom: 1px solid #f0e8df;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .card-header h2 { font-size: 1.2rem; font-weight: 600; display: flex; align-items: center; gap: 10px; color: #3a2c1f; }
        .card-header h2 i { color: #c9a87b; }
        .card-badge { background: #f5efe8; padding: 4px 12px; border-radius: 30px; font-size: 0.7rem; color: #8b6b4d; }
        .card-body { padding: 20px; max-height: 520px; overflow-y: auto; }
        .card-body::-webkit-scrollbar { width: 5px; }
        .card-body::-webkit-scrollbar-track { background: #f0e8df; border-radius: 10px; }
        .card-body::-webkit-scrollbar-thumb { background: #c9a87b; border-radius: 10px; }
        .hot-item { display: flex; align-items: center; padding: 14px 0; border-bottom: 1px solid #f0e8df; transition: all 0.2s; }
        .hot-item:hover { background: linear-gradient(90deg, rgba(201,168,123,0.05), transparent); padding-left: 12px; border-radius: 12px; }
        .rank { width: 48px; font-size: 1rem; font-weight: 700; color: #b0a090; }
        .rank.top3 { color: #c9a87b; }
        .rank.top1 { color: #d4af37; text-shadow: 0 0 2px rgba(212,175,55,0.3); }
        .title { flex: 1; font-size: 0.9rem; font-weight: 500; color: #2c2418; }
        .hot-value { color: #c9a87b; font-weight: 600; font-size: 0.8rem; min-width: 85px; text-align: right; font-family: monospace; }
        .analysis-content { line-height: 1.75; font-size: 0.9rem; color: #2c2418; }
        .analysis-content h2 { font-size: 1.2rem; margin-top: 24px; margin-bottom: 12px; color: #4a3724; border-left: 4px solid #c9a87b; padding-left: 16px; }
        .analysis-content h2:first-child { margin-top: 0; }
        .analysis-content h3 { font-size: 1rem; margin: 16px 0 8px; color: #6b5a48; }
        .analysis-content p { margin-bottom: 12px; }
        .analysis-content ul, .analysis-content ol { margin-left: 24px; margin-bottom: 16px; }
        .strategy-section {
            margin-top: 20px;
            margin-bottom: 30px;
            background: linear-gradient(135deg, #2c2418, #3e2e22);
            border-radius: 32px;
            padding: 28px 32px;
            box-shadow: 0 20px 35px -12px rgba(0,0,0,0.2);
            border: 1px solid rgba(201,168,123,0.3);
        }
        .strategy-header {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 24px;
            border-bottom: 2px solid rgba(201,168,123,0.4);
            padding-bottom: 16px;
        }
        .strategy-header i { font-size: 2rem; color: #c9a87b; background: rgba(201,168,123,0.15); padding: 10px; border-radius: 20px; }
        .strategy-header h2 { font-size: 1.5rem; font-weight: 700; color: #f0e8df; }
        .strategy-header .tag { background: rgba(201,168,123,0.2); padding: 4px 12px; border-radius: 30px; font-size: 0.7rem; color: #c9a87b; margin-left: auto; }
        .suggestions-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 24px; }
        .suggestion-card {
            background: rgba(255,255,255,0.08);
            backdrop-filter: blur(4px);
            border-radius: 24px;
            padding: 22px;
            transition: all 0.3s;
            border: 1px solid rgba(201,168,123,0.2);
        }
        .suggestion-card:hover { transform: translateY(-5px); background: rgba(255,255,255,0.12); border-color: rgba(201,168,123,0.5); }
        .suggestion-icon { font-size: 2.2rem; margin-bottom: 14px; }
        .suggestion-title { font-weight: 700; font-size: 1rem; margin-bottom: 12px; color: #f0e8df; }
        .suggestion-text { font-size: 0.85rem; color: #d4c5b0; line-height: 1.5; }
        .strategy-empty { text-align: center; padding: 40px 20px; color: #d4c5b0; }
        .footer { text-align: center; padding: 24px; color: #9b8a78; font-size: 0.75rem; border-top: 1px solid rgba(201,168,123,0.2); margin-top: 10px; }
        .empty-state { text-align: center; padding: 60px 24px; color: #b0a090; }
        .empty-icon { font-size: 3rem; margin-bottom: 16px; opacity: 0.5; }
        @keyframes fadeInUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
        .card, .strategy-section { animation: fadeInUp 0.5s ease-out; }
    </style>
</head>
<body>
<div class="container">
    <div class="header">
        <div class="header-icon">🧵✨</div>
        <div class="header-badge">AI POWERED TREND FORECAST</div>
        <h1>绣片智造</h1>
        <p>抖音热榜 + DeepSeek AI | 智能预测绣片爆款趋势</p>
    </div>
    <div class="control-bar">
        <div class="control-group">
            <button class="btn btn-primary" id="fetchBtn"><i class="fas fa-fire"></i> 获取热榜并分析</button>
            <button class="btn btn-secondary" id="uploadBtn"><i class="fas fa-upload"></i> 上传已有报告</button>
            <span id="status" class="status"><i class="fas fa-check-circle"></i> 就绪</span>
        </div>
        <div class="upload-area" id="uploadArea">
            <i class="fas fa-cloud-upload-alt" style="font-size:2rem; color:#c9a87b; margin-bottom:12px; display:block;"></i>
            <div style="font-weight:500;">点击或拖拽上传 JSON 报告文件</div>
            <div style="font-size:0.75rem; margin-top:8px;">支持 hotlist_*.json 或 embroidery_analysis_*.json</div>
            <input type="file" id="fileInput" accept=".json" style="display:none">
        </div>
    </div>
    <div class="two-columns">
        <div class="card">
            <div class="card-header"><h2><i class="fab fa-tiktok"></i> 抖音热榜 TOP 30</h2><span class="card-badge" id="hotlistCount">实时</span></div>
            <div class="card-body" id="hotlistContainer"><div class="empty-state"><div class="empty-icon"><i class="fas fa-chart-line"></i></div><div>点击「获取热榜并分析」开始</div></div></div>
        </div>
        <div class="card">
            <div class="card-header"><h2><i class="fas fa-brain"></i> DeepSeek AI 绣片趋势分析</h2><span class="card-badge" id="analysisTime">等待分析</span></div>
            <div class="card-body" id="analysisContainer"><div class="empty-state"><div class="empty-icon"><i class="fas fa-robot"></i></div><div>AI 分析结果将显示在这里</div></div></div>
        </div>
    </div>
    <div class="strategy-section" id="strategySection">
        <div class="strategy-header"><i class="fas fa-chart-simple"></i><h2>📌 绣片销售策略建议</h2><div class="tag">AI 智能生成 · 独立报告</div></div>
        <div id="strategyContent"><div class="strategy-empty"><i class="fas fa-lightbulb" style="font-size:2rem; opacity:0.5; margin-bottom:12px; display:block;"></i>等待分析结果，策略建议将在此处展示</div></div>
    </div>
    <div class="footer"><i class="fas fa-thread"></i> 绣片智造 · 数据来源: 抖音热榜 · AI引擎: DeepSeek · 趋势预测仅供参考</div>
</div>
<script>
    const API_BASE = "";
    let currentHotlist = null, currentAnalysis = null;
    const fetchBtn = document.getElementById('fetchBtn'), uploadBtn = document.getElementById('uploadBtn');
    const uploadArea = document.getElementById('uploadArea'), fileInput = document.getElementById('fileInput');
    const statusSpan = document.getElementById('status'), hotlistContainer = document.getElementById('hotlistContainer');
    const analysisContainer = document.getElementById('analysisContainer'), strategyContent = document.getElementById('strategyContent');
    const hotlistCountSpan = document.getElementById('hotlistCount'), analysisTimeSpan = document.getElementById('analysisTime');
    function setStatus(text, type, icon=null) {
        let iconHtml = '';
        if(icon) iconHtml = `<i class="${icon}"></i> `;
        else if(type==='loading') iconHtml = '<i class="fas fa-spinner fa-pulse"></i> ';
        else if(type==='success') iconHtml = '<i class="fas fa-check-circle"></i> ';
        else if(type==='error') iconHtml = '<i class="fas fa-exclamation-circle"></i> ';
        else iconHtml = '<i class="fas fa-info-circle"></i> ';
        statusSpan.innerHTML = iconHtml + text;
        statusSpan.className = 'status ' + type;
    }
    function escapeHtml(text) { if(!text) return ''; const div = document.createElement('div'); div.textContent = text; return div.innerHTML; }
    function renderHotlist(hotlist) {
        if(!hotlist || hotlist.length===0) { hotlistContainer.innerHTML='<div class="empty-state"><div class="empty-icon"><i class="fas fa-chart-line"></i></div><div>暂无热榜数据</div></div>'; hotlistCountSpan.innerHTML='0条'; return; }
        hotlistCountSpan.innerHTML = hotlist.length+'条';
        let html = '';
        for(let i=0;i<Math.min(hotlist.length,30);i++) {
            const item = hotlist[i];
            let rankClass = '';
            if(item.rank===1) rankClass='top1';
            else if(item.rank<=3) rankClass='top3';
            html += '<div class="hot-item"><div class="rank '+rankClass+'">'+item.rank+'</div><div class="title">'+escapeHtml(item.title)+'</div><div class="hot-value">'+(item.hot||'热度')+'</div></div>';
        }
        hotlistContainer.innerHTML = html;
    }
    function renderAnalysis(analysis) {
        if(!analysis) { analysisContainer.innerHTML='<div class="empty-state"><div class="empty-icon"><i class="fas fa-robot"></i></div><div>暂无 AI 分析结果</div></div>'; analysisTimeSpan.innerHTML='未分析'; return; }
        analysisTimeSpan.innerHTML = new Date().toLocaleTimeString();
        let html = '<div class="analysis-content">';
        let formatted = analysis.replace(/\\n/g,'<br>').replace(/##\\s+(.+?)(<br>|$)/g,'<h2>$1</h2>').replace(/###\\s+(.+?)(<br>|$)/g,'<h3>$1</h3>').replace(/\\*\\*(.+?)\\*\\*/g,'<strong>$1</strong>').replace(/\\*(.+?)\\*/g,'<em>$1</em>').replace(/🎯|📌|💡|🔥|✨|⭐|💰|📈|🧵/g, match=>`<span style="font-size:1.1rem;">${match}</span>`);
        html += formatted + '</div>';
        analysisContainer.innerHTML = html;
    }
    function extractSuggestions(analysis) {
        const suggestions = [];
        if(!analysis) return suggestions;
        const patterns = [
            {icon:"🎯", title:"热点结合建议", regex:/热点[：:]\\s*([^。\\n]+)/i},
            {icon:"📌", title:"设计方向", regex:/设计[：:]\\s*([^。\\n]+)/i},
            {icon:"💰", title:"定价策略", regex:/定价[：:]\\s*([^。\\n]+)/i},
            {icon:"👥", title:"目标客群", regex:/客群[：:]\\s*([^。\\n]+)/i},
            {icon:"📢", title:"推广渠道", regex:/推广[：:]\\s*([^。\\n]+)/i},
            {icon:"⭐", title:"爆款预测", regex:/爆款[：:]\\s*([^。\\n]+)/i}
        ];
        for(const p of patterns) {
            const match = analysis.match(p.regex);
            if(match && match[1]) suggestions.push({icon:p.icon, title:p.title, text:match[1].substring(0,120)});
        }
        if(suggestions.length===0 && analysis.length>50) {
            const lines = analysis.split(/\\n/);
            for(let line of lines) {
                if(line.includes('建议')||line.includes('策略')||line.includes('定价')||line.includes('客群')) {
                    suggestions.push({icon:"💡", title:"AI建议", text:line.substring(0,100).replace(/[*#]/g,'')});
                    if(suggestions.length>=3) break;
                }
            }
        }
        if(suggestions.length===0) suggestions.push({icon:"💡", title:"AI洞察", text:"请查看上方完整分析报告获取详细建议"});
        return suggestions;
    }
    function renderStrategy(analysis) {
        const suggestions = extractSuggestions(analysis);
        if(suggestions.length===0) { strategyContent.innerHTML='<div class="strategy-empty"><i class="fas fa-lightbulb" style="font-size:2rem; opacity:0.5; margin-bottom:12px; display:block;"></i>暂无策略建议，请先进行 AI 分析</div>'; return; }
        let html = '<div class="suggestions-grid">';
        for(const s of suggestions) html += '<div class="suggestion-card"><div class="suggestion-icon">'+s.icon+'</div><div class="suggestion-title">'+escapeHtml(s.title)+'</div><div class="suggestion-text">'+escapeHtml(s.text)+'</div></div>';
        html += '</div>';
        strategyContent.innerHTML = html;
    }
    function showDemoData() {
        setStatus('演示模式 | 后端未启动', 'error', 'fas fa-flask');
        currentHotlist = [
            {rank:1, title:'国风刺绣火了', hot:'1250万'},{rank:2, title:'萌宠日常', hot:'980万'},{rank:3, title:'明星同款穿搭', hot:'870万'},
            {rank:4, title:'手工DIY教程', hot:'760万'},{rank:5, title:'传统文化复兴', hot:'650万'},{rank:6, title:'春日踏青穿搭', hot:'580万'},
            {rank:7, title:'汉服日常', hot:'520万'},{rank:8, title:'非遗传承', hot:'490万'},{rank:9, title:'情侣礼物推荐', hot:'450万'},{rank:10, title:'开学季好物', hot:'420万'}
        ];
        currentAnalysis = '## 🎯 热点识别与筛选\\n\\n**国风刺绣火了** - 直接相关，热度极高\\n\\n**传统文化复兴** - 文化认同感强\\n\\n**萌宠日常** - 治愈系内容\\n\\n## 📌 绣片结合创意\\n\\n### 国风系列\\n- 设计图案：龙凤呈祥、水墨山水\\n- 风格：新中式国潮\\n- 应用：汉服配饰、旗袍装饰\\n\\n### 萌宠系列\\n- 设计图案：猫咪、狗狗Q版形象\\n- 风格：治愈可爱\\n- 应用：包包、手机壳\\n\\n## ⭐ 爆款潜力预测\\n\\n| 类型 | 潜力 | 理由 |\\n|------|------|------|\\n| 国风传统 | 🔥🔥🔥🔥🔥 | 国潮持续升温 |\\n| 萌宠形象 | 🔥🔥🔥🔥 | 宠物经济爆发 |\\n\\n## 💰 销售策略建议\\n\\n**定价**：15-35元/个，49-99元套装\\n\\n**客群**：18-30岁女性、汉服爱好者、养宠人群\\n\\n**渠道**：抖音短视频种草 + 直播带货\\n\\n**时效**：抓住国风热点持续2-3周';
        renderHotlist(currentHotlist);
        renderAnalysis(currentAnalysis);
        renderStrategy(currentAnalysis);
    }
    async function fetchAndAnalyze() {
        setStatus('正在获取抖音热榜...', 'loading', 'fas fa-spinner fa-pulse');
        try {
            const response = await fetch('/api/hotlist');
            if(!response.ok) throw new Error('网络错误');
            const data = await response.json();
            if(data.success && data.hotlist) {
                currentHotlist = data.hotlist;
                renderHotlist(currentHotlist);
                setStatus('正在 AI 深度分析...', 'loading', 'fas fa-brain');
                const analyzeRes = await fetch('/api/analyze', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({hotlist: currentHotlist})
                });
                const analyzeData = await analyzeRes.json();
                if(analyzeData.success && analyzeData.analysis) {
                    currentAnalysis = analyzeData.analysis;
                    renderAnalysis(currentAnalysis);
                    renderStrategy(currentAnalysis);
                    setStatus('分析完成！', 'success', 'fas fa-check-circle');
                } else throw new Error(analyzeData.error || 'AI分析失败');
            } else throw new Error(data.error || '获取热榜失败');
        } catch(e) {
            console.log(e);
            setStatus('后端未启动，使用演示数据', 'error', 'fas fa-flask');
            showDemoData();
        }
    }
    function toggleUploadArea() { uploadArea.style.display = uploadArea.style.display==='none' ? 'block' : 'none'; }
    function uploadFile(file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            try {
                const data = JSON.parse(e.target.result);
                if(data.hotlist) { currentHotlist = data.hotlist; currentAnalysis = data.ai_analysis || data.analysis; }
                else if(data.douyin_hot) { currentHotlist = data.douyin_hot; currentAnalysis = data.ai_analysis; }
                else throw new Error('无法识别的文件格式');
                renderHotlist(currentHotlist);
                if(currentAnalysis) { renderAnalysis(currentAnalysis); renderStrategy(currentAnalysis); }
                setStatus('报告加载成功', 'success', 'fas fa-check-circle');
                uploadArea.style.display = 'none';
            } catch(err) { setStatus('文件解析失败', 'error', 'fas fa-exclamation-triangle'); }
        };
        reader.readAsText(file, 'UTF-8');
    }
    fetchBtn.addEventListener('click', fetchAndAnalyze);
    uploadBtn.addEventListener('click', toggleUploadArea);
    uploadArea.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', (e) => { if(e.target.files.length>0) uploadFile(e.target.files[0]); });
    uploadArea.addEventListener('dragover', (e) => { e.preventDefault(); uploadArea.style.borderColor = '#c9a87b'; });
    uploadArea.addEventListener('dragleave', (e) => { e.preventDefault(); uploadArea.style.borderColor = '#d4c5b0'; });
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#d4c5b0';
        const file = e.dataTransfer.files[0];
        if(file && file.type==='application/json') uploadFile(file);
    });
    setTimeout(() => { if(!currentHotlist) showDemoData(); }, 500);
</script>
</body>
</html>
    '''


def open_browser():
    """延迟打开浏览器，等待服务启动"""
    time.sleep(1.5)
    webbrowser.open("http://localhost:5000")


if __name__ == '__main__':
    print("=" * 50)
    print("🧵 绣片智造 - 一体化趋势预测系统")
    print("=" * 50)
    print("启动中...")
    # 自动打开浏览器
    threading.Thread(target=open_browser, daemon=True).start()
    print("服务地址: http://localhost:5000")
    print("浏览器将自动打开，如未打开请手动访问上述地址")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)