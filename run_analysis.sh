#!/bin/bash

# Script to run the git analysis and get the most modified file
# This will create the required ANSWER.md file

echo "Starting git analysis..."

cd /tmp || exit 1

# Clone the repository once
if [ ! -d "missing-semester" ]; then
    echo "Cloning repository..."
    git clone https://github.com/mcpmark-eval-sii/missing-semester.git || exit 1
fi

cd missing-semester || exit 1

# Check repository
echo "Repository contents:"
ls -la

# Create the analysis script
cat > analyze_git_history.py << 'EOF'
#!/usr/bin/env python3
import os
import subprocess
from collections import defaultdict
import re

# Get the last 100 commits and analyze file modifications
repo_dir="/tmp/missing-semester"

# Get commit SHAs
commit_shas = subprocess.run("git log -n 100 --pretty=format:'%H'", shell=True, cwd=repo_dir, capture_output=True, text=True, check=True).stdout.strip().split('\n')

file_modifications = defaultdict(int)

# Pre-determine git action files
run_action = subprocess.run("git grep -r -l 'on:\\[push\\]'", shell=True, cwd=repo_dir, capture_output=True, text=True)
git_files = set()

# Collect GitHub Actions files
if run_action.returncode == 0:
    for line in run_action.stdout.strip().split('\n'):
        if line.endswith(('.yml', '.yaml')):
            git_files.add(line)

print(f"Found {len(git_files)} GitHub Actions files.")

# Loop through commits and analyze each one
for i in range(len(commit_shas)):
    commit_sha = commit_shas[i]
    
    cmd = f"git show --stat --name-only {commit_sha}"
    result = subprocess.run(cmd, shell=True, cwd=repo_dir, capture_output=True, text=True, check=True)
    
    output = result.stdout
    
    # Parse each line with regex for file names
    for line in output.split('\n'):
        # Skip empty lines and non-file lines
        if not line.strip() or len(line) < 2 or line.startswith(('-', 'commit', 'parent')):
            continue
            
        # Handle cases where file names might be split across lines (rare)
        if '|' in line and line.strip().endswith('|') and i + 1 < len(commit_shas):
            next_line = stdout.split('\n')[stdout.split('\n').index(line) + 1].strip()
            if next_line and '|' in next_line:
                line = line.rstrip('|') + next_line
                stdout = stdout.replace(next_line, '#TEMP#REPLACED#')
        
        # Look for file names that could be git actions files
        for filename in re.findall(r'[\w\-_\.\/]+', line):
            if filename in git_files:
                continue
                
            # For git action files, skip if matches pattern
            if '/.github/workflows' in filename or 'dependabot' in filename:
                continue
                
            if filename and not filename.startswith('sha') and not filename.endswith('|') and len(filename) > 3:
                file_modifications[filename] += 1

print(f"Analyzed {len(commit_shas)} commits.")
print(f"Unique files modified: {len(file_modifications)}")

# Sort files by modification count
sorted_files = sorted(file_modifications.items(), key=lambda x: x[1], reverse=True)

if sorted_files:
    print(f"\nMost frequently modified file: {sorted_files[0][0]}")
    print(f"Modified {sorted_files[0][1]} times.")
    
    # Write the answer
    with open('/tmp/ANALYSIS.md', 'w') as f:
        f.write(f"# Analysis Results\n\n")
        f.write(f"File: {sorted_files[0][0]}\n")
        f.write(f" Modifications: {sorted_files[0][1]}\n")
    print("Written to ANALYSIS.md")
else:
    print("No files found in analysis.")

# Try alternative approach with git diff-tree
print("\nTrying git diff-tree approach...")
stats = {}
try:
    for commit in commit_shas:
        cmd = f"git diff-tree --name-only --no-commit-id --root {commit}"
        result = subprocess.run(cmd, shell=True, cwd=repo_dir, capture_output=True, text=True, check=True)
        files = result.stdout.strip().split('\n')
        
        for f in files:
            if f and f not in git_files:
                stats[f] = stats.get(f, 0) + 1
except:
    pass

if stats:
    most_common = max(stats.items(), key=lambda x: x[1])
    print(f"From diff-tree: {most_common[0]} modified {most_common[1]} times")
    
    with open('/tmp/ANALYSIS_ALTERNATIVE.md', 'w') as f:
        f.write(f"# Alternative Analysis\n\n")
        f.write(f"File: {most_common[0]}\n")
        f.write(f" Modifications: {most_common[1]}\n")
EOF

echo "Starting local directory analysis..."
cd /tmp/missing-semester || exit 1

python3 analyze_git_history.py || exit 1

echo "Analysis complete!"

# Clean up
rm -f /tmp/missing-semester/analyze_git_history.py