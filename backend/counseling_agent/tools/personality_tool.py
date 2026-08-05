"""
大五人格外置工具 — 基于关键词规则引擎
所有 Agent 均可调用，不占用 LLM 上下文 Token
"""


class Big5PersonalityTool:
    """离线人格判定工具：关键词匹配 → 人格标签 + 回复风格"""

    def __init__(self):
        self.personality_rules = {
            "high_neurotic": {
                "keywords": [
                    "焦虑", "担心", "紧张", "烦躁", "压力大", "失眠", "脆弱",
                    "不安", "害怕", "恐慌", "抑郁", "低落", "心累", "疲惫",
                    "胡思乱想", "钻牛角尖", "敏感", "多疑", "没安全感",
                    "容易哭", "情绪差", "控制不住", "心里堵", "心慌", "胸闷",
                    "纠结", "内耗", "自我怀疑", "自卑", "怕出错", "过度思考"
                ],
                "tag": "高焦虑敏感型",
                "style": "温和安抚"
            },
            "low_neurotic": {
                "keywords": [
                    "平静", "淡定", "冷静", "放松", "安稳", "心态好", "不焦虑",
                    "想得开", "无所谓", "不紧张", "情绪稳定", "从容", "平和",
                    "不纠结", "不内耗", "心大", "轻松", "踏实", "安心",
                    "不害怕", "不敏感", "不多疑", "有安全感", "自愈快"
                ],
                "tag": "高情绪稳定型",
                "style": "理性沟通"
            },
            "high_extravert": {
                "keywords": [
                    "爱聊天", "主动", "热闹", "分享", "朋友多", "外向",
                    "活泼", "开朗", "健谈", "爱说话", "社交", "聚会",
                    "人群中自在", "喜欢互动", "表达欲强", "爱热闹",
                    "不怕生", "自来熟", "爱表现", "精力旺盛", "喜欢被关注"
                ],
                "tag": "高外向社交型",
                "style": "鼓励表达"
            },
            "low_extravert": {
                "keywords": [
                    "独处", "安静", "不想说话", "回避社交", "怕麻烦", "内向",
                    "社恐", "慢热", "沉默", "少言", "喜欢一个人", "不爱热闹",
                    "怕生人", "社交累", "不主动", "低调", "不爱表达",
                    "喜欢安静", "宅", "不擅长聊天", "怕打扰别人"
                ],
                "tag": "低内向安静型",
                "style": "沉稳引导"
            },
            "high_openness": {
                "keywords": [
                    "好奇", "新鲜", "尝试", "创意", "想象", "艺术", "审美",
                    "喜欢学习", "思考人生", "灵活", "多变", "不拘一格",
                    "接受新事物", "喜欢改变", "脑洞大", "有想法", "爱探索",
                    "兴趣广泛", "喜欢挑战", "不保守", "愿意体验不同生活"
                ],
                "tag": "高开放探索型",
                "style": "启发思考"
            },
            "low_openness": {
                "keywords": [
                    "保守", "务实", "固执", "传统", "不喜欢改变", "稳定",
                    "按部就班", "踏实", "不爱新鲜", "怕变化", "不灵活",
                    "不爱思考抽象", "讲究实际", "不喜欢脑洞", "循规蹈矩",
                    "不接受新事物", "怕麻烦", "喜欢熟悉的东西"
                ],
                "tag": "低保守务实型",
                "style": "简洁直接"
            },
            "high_agreeable": {
                "keywords": [
                    "体谅", "温和", "配合", "理解", "友善", "温柔", "善良",
                    "为别人着想", "共情", "心软", "好说话", "包容", "耐心",
                    "不生气", "不争执", "乐于助人", "体贴", "照顾人",
                    "好相处", "不挑剔", "愿意让步", "和谐", "替人分忧"
                ],
                "tag": "高亲和友善型",
                "style": "耐心陪伴"
            },
            "low_agreeable": {
                "keywords": [
                    "自我", "强势", "直接", "固执", "不妥协", "较真",
                    "不爱让步", "挑剔", "脾气差", "冷漠", "不爱共情",
                    "以自我为中心", "不爱配合", "有主见", "强硬", "不服软",
                    "不爱解释", "不喜欢被指挥", "说话直"
                ],
                "tag": "低自我强势型",
                "style": "尊重边界"
            },
            "high_conscientious": {
                "keywords": [
                    "计划", "自律", "负责", "认真", "坚持", "有条理",
                    "守时", "严谨", "努力", "目标感", "追求完美", "靠谱",
                    "执行力强", "有规划", "不拖延", "自觉", "细致",
                    "有责任心", "踏实努力", "说到做到", "重视规则"
                ],
                "tag": "高尽责自律型",
                "style": "理性支持"
            },
            "low_conscientious": {
                "keywords": [
                    "随性", "散漫", "拖延", "无计划", "自由", "不想被管",
                    "不自律", "马虎", "敷衍", "三分钟热度", "没条理",
                    "爱迟到", "不守时", "不想努力", "摆烂", "佛系",
                    "走一步看一步", "不喜欢规划", "容易放弃"
                ],
                "tag": "低随性自由型",
                "style": "轻松陪伴"
            }
        }

    def extract_keywords(self, user_input: str) -> list:
        """从用户输入提取匹配的人格关键词"""
        keywords = []
        for rule in self.personality_rules.values():
            for kw in rule["keywords"]:
                if kw in user_input:
                    keywords.append(kw)
        return list(set(keywords))

    def judge_personality(self, user_input: str) -> dict:
        """核心能力：基于关键词匹配输出人格标签和回复风格"""
        keywords = self.extract_keywords(user_input)
        default_result = {"tag": "稳定普通型", "reply_style": "温和支持"}

        max_match = 0
        best_result = default_result
        for rule in self.personality_rules.values():
            match_count = sum(1 for kw in keywords if kw in rule["keywords"])
            if match_count > max_match:
                max_match = match_count
                best_result = {"tag": rule["tag"], "reply_style": rule["style"]}

        return best_result


# 全局单例
personality_tool = Big5PersonalityTool()
