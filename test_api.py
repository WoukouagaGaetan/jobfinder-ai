#!/usr/bin/env python3
"""
Script de test de l'API JobClassifier
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v1"

def load_sample_jobs():
    """Charge les offres de test"""
    with open("data/sample_jobs.json", "r", encoding="utf-8") as f:
        return json.load(f)

def test_health():
    """Test du health check"""
    print("\n" + "="*60)
    print("🏥 Testing Health Check")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))

def test_process_job(job_data):
    """Test du traitement d'une offre"""
    print("\n" + "="*60)
    print(f"🚀 Processing Job: {job_data['id']}")
    print(f"📋 Title: {job_data['title']}")
    print("="*60)
    
    response = requests.post(
        f"{BASE_URL}/jobs/process",
        json=job_data
    )
    
    if response.status_code == 200:
        result = response.json()
        
        print(f"\n✅ Job processed successfully!")
        print(f"\n📊 Classification Results:")
        print(f"  - Domain: {result['classification']['domain']} ({result['classification']['domain_confidence']:.2%})")
        print(f"  - Contract: {result['classification']['contract_type']} ({result['classification']['contract_confidence']:.2%})")
        print(f"  - Experience: {result['classification']['experience_level']} ({result['classification']['experience_confidence']:.2%})")
        print(f"  - Key Skills: {', '.join(result['classification']['key_skills'][:5])}")
        print(f"\n🔍 Extracted Data:")
        print(f"  - Salary: {result['extracted_data']['salary_min']}-{result['extracted_data']['salary_max']} {result['extracted_data']['salary_currency']}")
        print(f"  - Remote: {result['extracted_data']['remote_policy']}")
        print(f"  - Required Skills: {', '.join(result['extracted_data']['required_skills'][:5])}")
        print(f"\n⚙️  Processing:")
        print(f"  - Status: {result['processing_status']}")
        print(f"  - Duration: {result['processing_duration_ms']:.0f}ms")
        print(f"  - Needs Review: {result['classification']['needs_human_review']}")
        print(f"  - Is Duplicate: {result['is_duplicate']}")
        
        if result['classification']['needs_human_review']:
            print(f"\n⚠️  Review Reasons: {', '.join(result['classification']['review_reasons'])}")
        
        return result
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return None

def test_search():
    """Test de la recherche"""
    print("\n" + "="*60)
    print("🔍 Testing Search")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/jobs/search?top=10")
    
    if response.status_code == 200:
        results = response.json()
        print(f"Found {len(results)} jobs")
        
        for job in results[:3]:
            print(f"\n- {job['title']} ({job['company']})")
            print(f"  Domain: {job['domain']}, Contract: {job['contract_type']}")
    else:
        print(f"❌ Error: {response.status_code}")

def test_statistics():
    """Test des statistiques"""
    print("\n" + "="*60)
    print("📊 Testing Statistics")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/jobs/stats")
    
    if response.status_code == 200:
        stats = response.json()
        print(json.dumps(stats, indent=2, ensure_ascii=False))
    else:
        print(f"❌ Error: {response.status_code}")

def main():
    """Fonction principale"""
    print("\n" + "🤖 JobClassifier AI - API Test Suite ".center(60, "="))
    
    # 1. Health check
    test_health()
    
    # 2. Charger et traiter les offres
    jobs = load_sample_jobs()
    
    print(f"\n📦 Loaded {len(jobs)} sample jobs")
    
    for job in jobs[:3]:  # Traiter les 3 premières
        test_process_job(job)
        print("\n" + "-"*60)
    
    # 3. Test de recherche
    test_search()
    
    # 4. Statistiques
    test_statistics()
    
    print("\n" + "✨ Tests completed! ".center(60, "="))
    print("\n💡 Next steps:")
    print("  - Visit http://localhost:8000/docs for interactive API docs")
    print("  - Try different search queries")
    print("  - Process more jobs from data/sample_jobs.json")
    print()

if __name__ == "__main__":
    main()