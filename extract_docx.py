
import docx
import json
import re
from pypinyin import pinyin, Style

def get_pinyin(text):
    # Get pinyin with tones, separated by spaces
    py = pinyin(text, style=Style.TONE)
    return " ".join([i[0] for i in py])

def extract_docx(file_path):
    doc = docx.Document(file_path)
    data = []
    
    categories_list = ["传统技艺", "传统音乐", "传统美术", "传统戏剧", "曲艺", "民俗", "传统舞蹈", "民间文学", "传统医药", "鉴赏艺术", "传统体育、游艺与杂技"]
    origins_list = ["银川市", "中卫市", "吴忠市", "固原市", "石嘴山市", "中宁县", "西吉县", "隆德县", "泾源县", "同心县", "海原县", "红寺堡区"]

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text or any(x in text for x in ["一、", "二、", "核心词汇", "代表性非遗"]):
            continue
            
        item = {
            "name": "",
            "category": "其他",
            "english_name": "",
            "pinyin": "",
            "origin": "宁夏",
            "description": "",
            "inheritor": "-"
        }
        
        # Try to find category in brackets
        cat_match = re.search(r'[（\(]([^（\(\)]*?(?:传统|民俗|曲艺|文学|艺术|体育|医药)[^（\(\)]*?)[）\)]', text)
        if cat_match:
            cat_text = cat_match.group(1)
            for c in categories_list:
                if c in cat_text:
                    item["category"] = c
                    break
        
        # Try to find Name: usually before the first bracket or colon
        name_match = re.match(r'^([^（\(\)：:]+)', text)
        if name_match:
            item["name"] = name_match.group(1).strip()
            
        if not item["name"] or len(item["name"]) > 20:
             name_match = re.match(r'^([^：:]+)', text)
             if name_match:
                 item["name"] = name_match.group(1).strip()
        
        # English Name
        eng_match = re.search(r'(?::|：)\s*([a-zA-Z\s\(\)\-\'&,]{5,})', text)
        if eng_match:
            item["english_name"] = eng_match.group(1).strip()
            
        # Origin
        for o in origins_list:
            if o in text:
                item["origin"] = o
                break
                
        # Inheritor: Look for "传承人：xxx" or "传承人xxx"
        inheritor_match = re.search(r'传承人[：:]?\s*([^，。, \s]+)', text)
        if inheritor_match:
            item["inheritor"] = inheritor_match.group(1).strip()
            
        # Description
        if "：" in text:
            item["description"] = text.split("：", 1)[1].strip()
        elif ":" in text:
            item["description"] = text.split(":", 1)[1].strip()
        else:
            item["description"] = text
            
        if item["english_name"] and item["description"].startswith(item["english_name"]):
            item["description"] = item["description"][len(item["english_name"]):].strip()
            
        # Clean up description (remove origin and inheritor mentions if redundant at the end)
        item["description"] = re.sub(r'[，,]?\s*传承人[：:]?\s*[^，。, \s]+', '', item["description"])
        
        item["pinyin"] = get_pinyin(item["name"])
        
        if item["name"] and len(item["name"]) < 30:
            data.append(item)
                
    return data

if __name__ == "__main__":
    file_path = "1_国家级重点非遗项目核心词汇.docx"
    try:
        extracted_data = extract_docx(file_path)
        # Manual fixes
        for item in extracted_data:
            if item["name"] == "羊皮筏子": item["category"] = "传统技艺"
            if item["name"] == "竹编凉席": item["category"] = "传统技艺"
            if "蒿子面" in item["name"]: item["name"] = "中宁蒿子面制作技艺"
            if "贺兰砚" in item["name"]: item["name"] = "贺兰砚制作技艺"
            if "泥塑" in item["name"]: item["name"] = "杨氏家庭泥塑"
            
        seen = set()
        unique_data = []
        for item in extracted_data:
            if item["name"] not in seen:
                unique_data.append(item)
                seen.add(item["name"])
        
        with open("data.json", "w", encoding="utf-8") as f:
            json.dump(unique_data, f, ensure_ascii=False, indent=2)
        print(f"Extracted {len(unique_data)} items")
    except Exception as e:
        print(f"Error: {e}")
