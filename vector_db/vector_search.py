import os
from sentence_transformers import SentenceTransformer
import chromadb
import numpy as np
import config
from kb_manager.dynamic_kb import dynamic_kb  

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

def _is_kb_available(chroma_dir: str) -> bool:
    """Check if KB exists and has content"""
    if not os.path.exists(chroma_dir) or not os.listdir(chroma_dir):
        print("❌ Chroma directory missing or empty")
        return False
    
    try:
        client = chromadb.PersistentClient(path=chroma_dir)
        collection = client.get_collection("langchain")
        count = collection.count()
        print(f"📊 KB has {count} documents")
        return count > 0
    except Exception as e:
        print(f"❌ KB collection error: {e}")
        return False

def _generate_dynamic_entry(issue_text: str) -> dict:
    """Generate dynamic KB entry only when KB is truly unavailable"""
    print(f"🔄 Generating dynamic KB entry for: {issue_text}")
    dynamic_entry = dynamic_kb.generate_kb_entry(issue_text)
    
    return {
        "kb_id": None,  
        "use_case": dynamic_entry["use_case"],
        "required_info": dynamic_entry["required_info"],
        "solution_steps": dynamic_entry["solution_steps"],
        "similarity": 0.0,
        "source": "dynamic"  
    }

def search_kb_issue(issue_text: str, chroma_dir: str = config.CHROMA_DIR, top_k: int = 3, threshold: float = 0.6):
    """
    Semantic search for a user issue in KB using direct ChromaDB
    """
    try:
        print(f"🔍 Searching KB for: '{issue_text}'")
        
        if not _is_kb_available(chroma_dir):
            print("⚠️ Chroma DB not found or empty - generating dynamic KB entry")
            return _generate_dynamic_entry(issue_text)

        # Use direct ChromaDB client
        client = chromadb.PersistentClient(path=chroma_dir)
        
        try:
            collection = client.get_collection("langchain")
            count = collection.count()
            print(f"📊 Found {count} documents in KB")
            
            if count == 0:
                print("⚠️ KB collection is empty - generating dynamic KB entry")
                return _generate_dynamic_entry(issue_text)
                
        except Exception as e:
            print(f"⚠️ Chroma collection not found: {e} - generating dynamic KB entry")
            return _generate_dynamic_entry(issue_text)

        # Embed the user issue
        issue_embedding = embedding_model.encode([issue_text]).tolist()[0]

        # Search in ChromaDB - FIXED: removed 'ids' from include parameter
        results = collection.query(
            query_embeddings=[issue_embedding],
            n_results=top_k,
            include=["metadatas", "documents", "distances"]  # Removed "ids"
        )

        print(f"📄 Search returned {len(results['documents'][0]) if results['documents'] else 0} results")
        
        if not results["documents"] or not results["documents"][0]:
            print("❌ No search results found - generating dynamic KB entry")
            return _generate_dynamic_entry(issue_text)

        # Convert distances to similarities
        def distance_to_similarity(distance):
            return 1.0 / (1.0 + distance)

        scored_results = []
        for i, (doc, metadata, distance) in enumerate(zip(
            results["documents"][0], 
            results["metadatas"][0], 
            results["distances"][0]
        )):
            similarity = distance_to_similarity(distance)
            print(f"  📊 Match {i+1}: '{doc[:50]}...' - similarity: {similarity:.3f}")
            
            if similarity >= threshold:
                # Convert string back to list for required_info and solution_steps
                required_info_str = metadata.get("required_info", "")
                solution_steps_str = metadata.get("solution_steps", "")
                
                # Get the ID from the metadata if available, otherwise generate one
                kb_id = metadata.get("kb_id", f"result_{i}")
                
                scored_results.append({
                    "kb_id": kb_id,
                    "use_case": doc,
                    "required_info": required_info_str.split("; ") if required_info_str else [],
                    "solution_steps": solution_steps_str.split("; ") if solution_steps_str else [],
                    "similarity": similarity,
                    "source": "kb"  
                })

        if not scored_results:
            print(f"⚠️ No match exceeded similarity threshold ({threshold})")
            # Return the best match anyway, but mark it as low confidence
            best_distance = min(results["distances"][0])
            best_similarity = distance_to_similarity(best_distance)
            best_index = results["distances"][0].index(best_distance)
            
            # Convert strings back to lists for the best match
            required_info_str = results["metadatas"][0][best_index].get("required_info", "")
            solution_steps_str = results["metadatas"][0][best_index].get("solution_steps", "")
            
            return {
                "kb_id": results["metadatas"][0][best_index].get("kb_id", "best_match"),
                "use_case": results["documents"][0][best_index],
                "required_info": required_info_str.split("; ") if required_info_str else [],
                "solution_steps": solution_steps_str.split("; ") if solution_steps_str else [],
                "similarity": best_similarity,
                "source": "kb_low_confidence"
            }

        # Pick the top match by similarity
        best_match = max(scored_results, key=lambda x: x["similarity"])
        best_match["source"] = "kb"
        print(f"✅ Best match: '{best_match['use_case'][:50]}...' with similarity {best_match['similarity']:.3f}")
        return best_match

    except Exception as e:
        print(f"❌ Error searching KB: {e}")
        import traceback
        traceback.print_exc()
        return {
            "kb_id": None,  
            "use_case": "IT Support Request",
            "required_info": ["Issue description", "Affected device", "Error messages"],
            "solution_steps": ["1. Gather information", "2. Diagnose issue", "3. Implement solution"],
            "similarity": 0.0,
            "source": "error_fallback"  
        }

def search_kb_issue_simple(user_text: str) -> dict:
    """
    Simplified version that always returns a dict with required structure
    for the routing system.
    """
    match = search_kb_issue(user_text)
    
    # Use the match regardless of source, but prefer KB matches
    if match:
        return {
            "required_info": match.get("required_info", []),
            "kb_id": match.get("kb_id"),  
            "use_case": match.get("use_case", "IT Support"),
            "source": match.get("source", "unknown")
        }
    else:
        return {
            "required_info": ["Issue description", "Affected device", "Error messages"],
            "kb_id": None,
            "use_case": "IT Support Request",
            "source": "fallback"
        }