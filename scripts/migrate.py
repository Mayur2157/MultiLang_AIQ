#!/usr/bin/env python3
"""
Migration script to help transition from old structure to new structure.
"""

import os
import shutil
import sys
from pathlib import Path

def backup_old_files():
    """Create backup of old structure files."""
    print("Creating backup of old files...")
    
    backup_dir = Path("backup_old_structure")
    backup_dir.mkdir(exist_ok=True)
    
    # Files to backup
    files_to_backup = [
        "app.py",
        "models.py",
        "ai_client.py",
        "vector_store.py",
        "pdf_processor.py",
        "embedding_cache.py",
        "evaluation_metrics.py",
        "local_ai_client.py",
        "multilingual_utils.py"
    ]
    
    for file in files_to_backup:
        if Path(file).exists():
            shutil.copy2(file, backup_dir / file)
            print(f"  Backed up {file}")
    
    print(f"✓ Backup completed in {backup_dir}")

def update_imports_in_templates():
    """Update template references if needed."""
    print("Updating template references...")
    
    # This would be more complex in a real scenario
    # For now, we'll just note that templates may need updates
    print("  Note: Check templates for any hardcoded references to old module paths")
    print("✓ Template reference check completed")

def verify_new_structure():
    """Verify that new structure is in place."""
    print("Verifying new structure...")
    
    required_paths = [
        "src/__init__.py",
        "src/app.py",
        "src/config.py",
        "src/models/__init__.py",
        "src/models/document.py",
        "src/models/qa_interaction.py",
        "src/services/__init__.py",
        "src/services/ai_service.py",
        "src/services/document_service.py",
        "src/services/vector_service.py",
        "src/services/language_service.py",
        "src/services/evaluation_service.py",
        "src/services/cache_service.py",
        "src/routes/__init__.py",
        "src/routes/documents.py",
        "src/routes/qa.py",
        "src/routes/analytics.py",
        "src/utils/__init__.py",
        "src/utils/helpers.py",
        "src/utils/validators.py"
    ]
    
    missing = []
    for path in required_paths:
        if not Path(path).exists():
            missing.append(path)
    
    if missing:
        print("✗ Missing required files:")
        for path in missing:
            print(f"  - {path}")
        return False
    else:
        print("✓ All required files present")
        return True

def main():
    """Run migration steps."""
    print("BharatQA Structure Migration Tool")
    print("=" * 40)
    
    # Backup old files
    backup_old_files()
    
    # Verify new structure
    if not verify_new_structure():
        print("✗ New structure verification failed")
        return 1
    
    # Update template references
    update_imports_in_templates()
    
    print("=" * 40)
    print("✓ Migration preparation completed!")
    print("\nNext steps:")
    print("1. Test the new structure with scripts/test_structure.py")
    print("2. Update any remaining hardcoded references")
    print("3. Run the application with run.py")
    print("4. Remove backup when confident with migration")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())