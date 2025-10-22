import os
import json
import re
from sentence_transformers import SentenceTransformer
import google.generativeai as genai
import chromadb
from kb_manager.kb_mtime import is_kb_modified, write_last_processed_time
import config


genai.configure(api_key=config.GOOGLE_API_KEY)
llm = genai.GenerativeModel(config.LLM_MODEL)
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


entry_prompt = """
You are an intelligent IT knowledge base assistant.

Analyze the KB text below and extract all knowledge base entries. Return a JSON array where each entry has:
- kb_id: number (extract from the text like [KB_ID: 1])
- use_case: string (the "Use Case:" line)
- required_info: array of strings (the bullet points under "Required Info:")
- solution_steps: array of strings (the numbered steps under "Solution Steps:")

KB Text:
{text}

Return ONLY valid JSON, no other text. Example format:
[
  {
    "kb_id": 1,
    "use_case": "Outlook Not Opening",
    "required_info": ["Operating System", "Account Type", "Error Message"],
    "solution_steps": ["Verify internet connectivity", "Check Outlook version", "Clear Outlook cache"]
  }
]
"""

def read_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

def extract_json_from_response(text: str):
    """Extract JSON from LLM response, handling markdown and other formats"""
    try:
        
        clean_text = re.sub(r'```json\s*', '', text)
        clean_text = re.sub(r'```\s*', '', clean_text)
        clean_text = clean_text.strip()
        
        
        json_match = re.search(r'\[.*\]', clean_text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        
      
        return json.loads(clean_text)
    except Exception as e:
        print(f"⚠️ JSON extraction failed: {e}")
        return None

def get_entries_from_llm(kb_text: str):
    try:
        prompt = entry_prompt.format(text=kb_text)
        print(f"📤 Sending prompt to LLM...")
        response = llm.generate_content(prompt)
        print(f"📥 LLM Response: {response.text[:200]}...")  
        entries = extract_json_from_response(response.text)
        if entries:
            print(f"✅ Successfully parsed {len(entries)} KB entries")
            return entries
        else:
            print("⚠️ Could not parse JSON from LLM response, using manual extraction")
            return extract_entries_manually(kb_text)
            
    except Exception as e:
        print(f"⚠️ Error getting KB entries from LLM: {e}")
        return extract_entries_manually(kb_text)

def extract_entries_manually(kb_text: str):
    """Manual extraction as fallback when LLM fails"""
    print("🔄 Using manual KB extraction...")
    entries = []
    
   
    kb_blocks = kb_text.split('--------------------------------------------------')
    
    for block in kb_blocks:
        if not block.strip():
            continue
            
        try:
         
            kb_id_match = re.search(r'\[KB_ID:\s*(\d+)\]', block)
            if not kb_id_match:
                continue
            kb_id = int(kb_id_match.group(1))
            
       
            use_case_match = re.search(r'Use Case:\s*(.+)', block)
            use_case = use_case_match.group(1).strip() if use_case_match else f"KB Entry {kb_id}"
            
           
            required_info = []
            required_section = re.search(r'Required Info:(.*?)(?=Solution Steps:|$)', block, re.DOTALL)
            if required_section:
                required_lines = required_section.group(1).strip().split('\n')
                for line in required_lines:
                    line = line.strip()
                    if line.startswith('-'):
                       
                        info = re.sub(r'^-\s*', '', line).strip()
                        if info:
                            required_info.append(info)
            
          
            solution_steps = []
            solution_section = re.search(r'Solution Steps:(.*?)(?=--------------------------------------------------|$)', block, re.DOTALL)
            if solution_section:
                solution_lines = solution_section.group(1).strip().split('\n')
                for line in solution_lines:
                    line = line.strip()
                    if line and (line[0].isdigit() or line.startswith('-')):
                        # Remove numbering or bullets
                        step = re.sub(r'^\d+\.\s*|^-\s*', '', line).strip()
                        if step:
                            solution_steps.append(step)
            
            entries.append({
                "kb_id": kb_id,
                "use_case": use_case,
                "required_info": required_info,
                "solution_steps": solution_steps
            })
            
        except Exception as e:
            print(f"⚠️ Error processing KB block: {e}")
            continue
    
    print(f"✅ Manually extracted {len(entries)} KB entries")
    return entries

def process_kb():
    """Process knowledge base using config paths"""
    try:
        kb_path = config.KB_FILE
        chroma_dir = config.CHROMA_DIR
        timestamp_file = "./last_processed.txt"

        print(f"🔍 Processing KB from: {kb_path}")
        print(f"🔍 Chroma DB directory: {chroma_dir}")

        if not os.path.exists(kb_path):
            print(f"❌ KB file not found: {kb_path}")
            return

       
        chroma_db_exists = os.path.exists(chroma_dir) and os.listdir(chroma_dir)
        
        if not is_kb_modified(kb_path, timestamp_file) and chroma_db_exists:
            print("⏩ KB not modified and Chroma DB exists — skipping processing.")
            return

        print("🔄 KB processing needed — extracting entries and embedding...")
        kb_text = read_file(kb_path)

        kb_entries = get_entries_from_llm(kb_text)
        if not kb_entries:
            print("❌ No KB entries could be extracted.")
            return

        texts, ids, metadatas = [], [], []
        for kb in kb_entries:
            texts.append(kb["use_case"])
            ids.append(str(kb["kb_id"]))
            
            
            required_info_str = "; ".join(kb.get("required_info", []))
            solution_steps_str = "; ".join(kb.get("solution_steps", []))
            
            metadatas.append({
                "required_info": required_info_str,  
                "solution_steps": solution_steps_str,  
                "kb_id": kb["kb_id"]  
            })
            
            print(f"📝 Entry {kb['kb_id']}: {kb['use_case']}")

     
        os.makedirs(chroma_dir, exist_ok=True)
        
     
        print("🔄 Generating embeddings...")
        embeddings = embedding_model.encode(texts).tolist()
        
       
        client = chromadb.PersistentClient(path=chroma_dir)
        
        try:
            client.delete_collection("langchain")
            print("🗑️ Deleted existing collection")
        except:
            print("📝 No existing collection to delete")
            
    
        collection = client.create_collection("langchain")
        
       
        collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        
        print(f"✅ Added {len(texts)} documents to Chroma DB")

        write_last_processed_time(timestamp_file, os.path.getmtime(kb_path))
        print(f"✅ KB processed and embedded: {len(kb_entries)} entries.")

    except Exception as e:
        print(f"❌ Error processing KB: {e}")
        import traceback
        traceback.print_exc()
            
    except Exception as e:
        print(f"⚠️ KB initialization failed: {e}")

def debug_kb_status():
    """Debug function to check KB status"""
    kb_path = config.KB_FILE
    chroma_dir = config.CHROMA_DIR
    timestamp_file = "./last_processed.txt"
    
    print(f"🔍 DEBUG KB Status:")
    print(f"📁 KB file exists: {os.path.exists(kb_path)}")
    if os.path.exists(kb_path):
        print(f"📁 KB file size: {os.path.getsize(kb_path)} bytes")
        with open(kb_path, 'r', encoding='utf-8') as f:
            content = f.read()
            print(f"📝 KB content preview: {content[:200]}...")
    
    print(f"📁 Chroma dir exists: {os.path.exists(chroma_dir)}")
    if os.path.exists(chroma_dir):
        files = os.listdir(chroma_dir)
        print(f"📁 Chroma dir files: {files}")
        print(f"📁 Chroma dir has files: {len(files) > 0}")
        
        try:
            client = chromadb.PersistentClient(path=chroma_dir)
            collections = client.list_collections()
            print(f"📊 Available collections: {[col.name for col in collections]}")
            
            if "langchain" in [col.name for col in collections]:
                collection = client.get_collection("langchain")
                count = collection.count()
                print(f"📊 Collection documents: {count}")
                
                if count > 0:
                    samples = collection.get(limit=min(3, count))
                    print(f"📝 Sample documents: {[doc[:50] + '...' for doc in samples['documents']]}")
            else:
                print("❌ 'langchain' collection not found")
                
        except Exception as e:
            print(f"❌ Collection error: {e}")
    
    
    if os.path.exists(kb_path) and os.path.exists(timestamp_file):
        kb_mtime = os.path.getmtime(kb_path)
        with open(timestamp_file, 'r') as f:
            last_processed = float(f.read().strip())
        print(f"⏰ KB modified: {kb_mtime > last_processed} (KB: {kb_mtime}, Last: {last_processed})")

def initialize_kb_if_missing():
    """Initialize KB if Chroma DB doesn't exist or is empty"""
    try:
        chroma_dir = config.CHROMA_DIR
        kb_path = config.KB_FILE
        
        print(f"🔄 Checking KB initialization...")
        print(f"📁 KB file: {kb_path}")
        print(f"📁 Chroma DB: {chroma_dir}")
        
        
        if not os.path.exists(kb_path):
            print(f"❌ KB file not found at: {kb_path}")
            return False
        
       
        chroma_db_ready = False
        if os.path.exists(chroma_dir) and os.listdir(chroma_dir):
            try:
                client = chromadb.PersistentClient(path=chroma_dir)
                collection = client.get_collection("langchain")
                count = collection.count()
                chroma_db_ready = count > 0
                print(f"📊 Chroma DB has {count} documents")
            except Exception as e:
                print(f"⚠️ Chroma DB check failed: {e}")
                chroma_db_ready = False
        
        if not chroma_db_ready:
            print("🔄 Chroma DB not ready - processing KB...")
            process_kb()
            return True
        else:
            print("✅ Chroma DB is ready")
            return True
            
    except Exception as e:
        print(f"⚠️ KB initialization failed: {e}")
        return False