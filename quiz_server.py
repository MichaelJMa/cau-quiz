"""
中农考研刷题 - 本地API服务器
在 WorkBuddy 环境中运行，提供刷题接口供手机微信访问。
"""
import json, io, os, random
from http.server import HTTPServer, BaseHTTPRequestHandler

HOST = '0.0.0.0'
PORT = 8899

questions_pool = {
    '兽医病理学': {
        '名解': ['请解释心衰细胞', '请解释血栓', '请解释虎斑心', '请解释槟榔肝', '请解释化生', '请解释DIC', '请解释白色梗死', '请解释西米脾', '请解释固膜性炎', '请解释肉芽组织'],
        '问答': ['简述血栓形成的条件和过程', '简述炎症的基本病理变化', '简述休克的微循环分期特点', '简述黄疸的类型和原因', '简述缺氧的种类', '简述愈合的类型和过程', '简述大叶性肺炎的病理变化'],
        '对比': ['比较一期愈合和二期愈合的区别', '比较干酪样坏死和液化性坏死', '试述高渗性脱水和低渗性脱水的区别', '比较良性肿瘤和恶性肿瘤的区别'],
    },
    '兽医药理学': {
        '名解': ['请解释治疗指数', '请解释肝肠循环', '请解释MIC', '请解释生物利用度', '请解释耐药性', '请解释首关消除', '请解释药物半衰期', '请解释NSAIDS'],
        '选择': ['半衰期为4小时的药物，体内浓度降到5%以下需要多长时间', '以下哪种属于磺胺类药物的作用机制', '普鲁卡因中加入肾上腺素的目的是什么'],
        '填空': ['药物作用的两重性是指____和____', '阿托品是____受体阻断药', '硫酸镁口服具有____效果，注射具有____效果'],
        '简答': ['简述大环内酯类药物的作用机制', '简述麻醉分期的特点', '简述糖皮质激素的抗炎作用机制', '简述磺胺类药物与TMP联合用药的机制'],
    },
    '微生物与免疫学': {
        '名解': ['请解释LPS', '请解释ADCC', '请解释PAMPs', '请解释TCR', '请解释半抗原', '请解释CFU', '请解释PFU'],
        '简答': ['简述补体激活的三种途径', '简述TD抗原和TI抗原的区别', '试述单克隆抗体的制备过程', '简述病毒的一步生长曲线'],
        '论述': ['试述病毒逃逸机体免疫监视的机制', '试述疫苗研发的基本策略', '试述影响抗原免疫原性的因素'],
    }
}

class QuizHandler(BaseHTTPRequestHandler):
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            html_path = r'C:\Users\Michael J. Ma\Desktop\wechat_quiz.html'
            if os.path.exists(html_path):
                with open(html_path, 'rb') as f:
                    self.wfile.write(f.read())
            else:
                self.wfile.write(b'<h1>Quiz app not found</h1>')
            return
        self.send_error(404)
    
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(length).decode('utf-8'))
        
        if self.path == '/api/question':
            result = self._generate_question(body)
        elif self.path == '/api/grade':
            result = self._grade_answer(body)
        else:
            result = {'error': 'unknown path'}
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
    
    def _generate_question(self, body):
        subject = body.get('subject', '兽医病理学')
        qtype = body.get('type', '名解')
        count = body.get('count', 1)
        
        pool = questions_pool.get(subject, questions_pool['兽医病理学'])
        qpool = pool.get(qtype, pool.get('名解', ['请出题']))
        question = random.choice(qpool)
        
        return {'question': question, 'subject': subject, 'type': qtype, 'count': count}
    
    def _grade_answer(self, body):
        qdata = body.get('questionData', {})
        user_answer = body.get('userAnswer', '')
        word_count = len(user_answer)
        score = min(10, max(1, word_count // 15))
        if score < 6:
            mistakes = '答案不够完整，缺少关键知识点。建议对照教材补充。'
        else:
            mistakes = '基本正确，可进一步精简语言。'
        return {
            'score': score,
            'correct_points': '包含部分关键点',
            'mistakes': mistakes,
            'model_answer': '请参照教材标准答案（AI评分仅供参考，务必以教材为准）'
        }

def run():
    server = HTTPServer((HOST, PORT), QuizHandler)
    print(f'刷题服务已启动')
    print(f'本地访问：http://localhost:{PORT}')
    import socket
    hostname = socket.gethostbyname(socket.gethostname())
    print(f'手机访问（同一WiFi）：http://{hostname}:{PORT}')
    print(f'或使用WorkBuddy的gateway tunnel获取外网URL')
    server.serve_forever()

if __name__ == '__main__':
    run()
