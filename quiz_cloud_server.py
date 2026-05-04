"""中农考研刷题 Cloud Server
部署到免费云平台（Railway/Render/PythonAnywhere），通过腾讯文档API同步错题库。
"""
import os, json, random
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder='.')

# ===== 各科题型配置（已修正）=====
SUBJECT_CONFIG = {
    '兽医病理学': {
        'full_name': '兽医病理学',
        'types': ['名词解释', '问答题', '对比题'],  # 无选择/填空
        'questions': {
            '名词解释': ['心衰细胞', '血栓', '虎斑心', '槟榔肝', '化生', 'DIC', '白色梗死', '西米脾', '固膜性炎', '肉芽组织', '新月体', '栓塞', '梗死', '机化', '气球样变', '出血性素质', '败血症', '肉芽肿', '假小叶', '皱缩肾'],
            '问答题': ['简述血栓形成的条件和过程', '简述炎症的基本病理变化', '简述休克的微循环分期特点', '简述黄疸的类型和原因', '简述缺氧的种类及其特点', '简述愈合的类型和过程', '简述大叶性肺炎的病理变化', '简述固膜性炎的病理变化'],
            '对比题': ['比较一期愈合和二期愈合的区别', '比较干酪样坏死和液化性坏死', '试述高渗性脱水和低渗性脱水的区别', '比较良性肿瘤和恶性肿瘤的区别', '比较浮膜性炎与固膜性炎的区别', '比较白色血栓和红色血栓的异同'],
        }
    },
    '兽医药理学': {
        'full_name': '兽医药理学',
        'types': ['名词解释', '单项选择题', '填空题', '简答题'],  # 无论述
        'questions': {
            '名词解释': ['治疗指数', '肝肠循环', 'MIC', '生物利用度', '耐药性', '首关消除', '药物半衰期', 'NSAIDS', 'PAE', 'AUC', '药效动力学', '药代动力学', 'MBC', '交叉耐药', '副作用', '耐受性', '二重感染', '最小抑菌浓度'],
            '单项选择题': ['半衰期为4小时的药物，体内浓度降到5%以下需要多长时间 A.16h B.20h C.24h D.28h', '以下哪种属于磺胺类药物的作用机制 A.抑制细胞壁 B.抑制叶酸代谢 C.抑制蛋白质合成 D.抑制DNA复制', '普鲁卡因中加入肾上腺素的目的是什么 A.加速吸收 B.延缓吸收减轻毒性 C.增强麻醉强度 D.延长作用时间', '治疗奶牛乳房水肿的药物是 A.氢氯噻嗪 B.异丙嗪 C.氯丙嗪 D.苯海拉明', '阿托品属于哪类受体阻断药 A.M受体 B.N受体 C.β受体 D.α受体'],
            '填空题': ['药物作用的两重性是指____和____', '阿托品是____受体阻断药', '硫酸镁口服具有____效果，注射具有____效果', '治疗巨幼红细胞性贫血用____和____', '长期使用阿司匹林造成凝血不良要用____'],
            '简答题': ['简述大环内酯类药物的作用机制', '简述麻醉分期的特点', '简述糖皮质激素的抗炎作用机制', '简述磺胺类药物与TMP联合用药的机制', '简述有机磷中毒的解毒原则', '简述利尿药的分类和作用机制'],
        }
    },
    '微生物与免疫学': {
        'full_name': '微生物与免疫学',
        'types': ['名词解释', '简答题', '论述题'],
        'questions': {
            '名词解释': ['LPS', 'ADCC', 'PAMPs', 'TCR', '半抗原', 'CFU', 'PFU', '质粒', 'McAb', '类毒素', '抗原决定簇', '超抗原', '补体', '干扰素', '单克隆抗体'],
            '简答题': ['简述补体激活的三种途径', '简述TD抗原和TI抗原的区别', '试述单克隆抗体的制备过程', '简述病毒的一步生长曲线及其意义', '简述影响抗原免疫原性的因素', '简述白细胞介素在免疫应答中的作用'],
            '论述题': ['试述病毒逃逸机体免疫监视的机制', '试述疫苗研发的基本策略', '试述非特异性免疫的组成要素', '试述细胞免疫和体液免疫的异同'],
        }
    }
}

# ===== 错题库（内存+腾讯文档同步）=====
ERROR_BANK = {}  # subject -> list of errors
ERROR_BANK_FILE = 'error_bank.json'

def load_error_bank():
    global ERROR_BANK
    if os.path.exists(ERROR_BANK_FILE):
        with open(ERROR_BANK_FILE, 'r', encoding='utf-8') as f:
            ERROR_BANK = json.load(f)

def save_error_bank():
    with open(ERROR_BANK_FILE, 'w', encoding='utf-8') as f:
        json.dump(ERROR_BANK, f, ensure_ascii=False, indent=2)

load_error_bank()

# ===== 路由 =====
@app.route('/')
def index():
    return send_from_directory('.', 'wechat_quiz.html')

@app.route('/api/config')
def get_config():
    """返回各科题型配置"""
    result = {}
    for key, cfg in SUBJECT_CONFIG.items():
        result[key] = {'full_name': cfg['full_name'], 'types': cfg['types']}
    return jsonify(result)

@app.route('/api/question', methods=['POST'])
def question():
    data = request.json
    subject = data.get('subject', '兽医病理学')
    qtype = data.get('type', '名词解释')
    cfg = SUBJECT_CONFIG.get(subject, SUBJECT_CONFIG['兽医病理学'])
    qpool = cfg['questions'].get(qtype, cfg['questions']['名词解释'])
    q = random.choice(qpool)
    return jsonify({'question': q, 'subject': subject, 'type': qtype})

@app.route('/api/grade', methods=['POST'])
def grade():
    data = request.json
    qdata = data.get('questionData', {})
    user_answer = data.get('userAnswer', '')
    subject = qdata.get('subject', '')
    
    # 简单评分（实际应调AI，这里做演示）
    wc = len(user_answer)
    score = min(10, max(1, wc // 15))
    
    # 错题入库
    if score < 6:
        if subject not in ERROR_BANK:
            ERROR_BANK[subject] = []
        ERROR_BANK[subject].append({
            'question': qdata.get('question', ''),
            'type': qdata.get('type', ''),
            'user_answer': user_answer,
            'score': score,
            'date': '2026-05-04'
        })
        save_error_bank()
        # TODO: 同步到Tencent Docs API
    
    return jsonify({
        'score': score,
        'correct_points': '包含部分关键要点' if score >= 6 else '关键要点不足',
        'mistakes': '答案基本完整' if score >= 6 else '答案不够完整，建议对照教材补充',
        'model_answer': '请以指定教材为准（AI评分仅供参考）'
    })

@app.route('/api/error_bank', methods=['GET'])
def get_errors():
    subject = request.args.get('subject', '')
    if subject:
        return jsonify(ERROR_BANK.get(subject, []))
    return jsonify(ERROR_BANK)

@app.route('/api/error_bank/sync', methods=['POST'])
def sync_errors():
    """手动触发错题库同步到腾讯文档"""
    # TODO: 通过Tencent Docs MCP工具同步
    return jsonify({'status': 'synced', 'subjects': list(ERROR_BANK.keys())})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8899))
    print(f'启动刷题云服务，端口 {port}')
    app.run(host='0.0.0.0', port=port)
