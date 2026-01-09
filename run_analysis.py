#!/usr/bin/env python3
import os
import subprocess
import json
from collections import defaultdict

def main():
    # Clone the target repository
    target_repo = "git@github.com:mcpmark-eval-sii/missing-semester.git"
    clone_path = "/tmp/missing-semester"
    subprocess.run(f"git clone {target_repo} {clone_path}", shell=True, check=True)
    os.chdir(clone_path)
    
    # Get the last 100 commits with full diffs
    print("Getting the last 100 commits...")
    cmd = "git log -n 100 --pretty=format:'%H' --no-pager"
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=True)
    commit_shas = result.stdout.strip().split('\n')
    
    file_modifications = defaultdict(int)
    github_actions_files = set()
    
    # First, collect all GitHub Actions related files
    print("Collecting GitHub Actions related files...")
    result = subprocess.run("find . -path './.github/workflows/*' -o -path './.github/dependabot.yml'", 
                          shell=True, capture_output=True, text=True, check=True)
    if result.stdout:
        for line in result.stdout.strip().split('\n'):
            if line.startswith('./'):
                github_actions_files.add(line[2:])  # Remove the leading './'
    
    if github_actions_files:
        print(f"Found {len(github_actions_files)} GitHub Actions related files:")
        for f in sorted(github_actions_files):
            print(f"- {f}")
    
    # Now analyze each commit
    total_commits = len(commit_shas)
    for i, sha in enumerate(commit_shas, 1):
        result = subprocess.run(f"git show --name-only {sha}", shell=True, capture_output=True, text=True, check=True)
        files_changed = result.stdout.strip().split('\n')
        
        # Remove empty lines
        files_changed = [f for f in files_changed if f.strip()]
        
        for file_path in files_changed:
            # Remove the initial "commit " line if present
            if file_path.startswith("commit "):
                continue
                
            # Skip GitHub Actions files
            if file_path in github_actions_files:
                print(f"Skipping GitHub Actions file: {file_path}")
                continue
                
            file_modifications[file_path] += 1
            print(f"\n[{i}/{total_commits}] Commit {sha[:8]} modified: {file_path}")
    
    # Sort files by modification count
    sorted_files = sorted(file_modifications.items(), key=lambda x: x[1], reverse=True)
    
    # Generate report
    print("\n")
    print("# File Modification Count Report")
    print(f"Analyzed {total_commits} commits")
    print(f"Found {len(file_modifications)} non-GitHub Actions files\n")
    
    print("## Most Frequently Modified Files")
    for i, (file_path, count) in enumerate(sorted_files[:20], 1):
        print(f"{i}. {file_path}: {count} modifications")
    
    # Write to output file
    with open("ANSWER.md", "w") as f:
        f.write("# Most Frequently Modified File\n\n")
        f.write("Based on analysis of the last 100 commits, excluding GitHub Actions related files.\n\n")
        most_modified_file = sorted_files[0][0]
        f.write(f"## Answer\n\n")
        f.write(f"{most_modified_file}")
        
    # Also create a detailed summary
    with open("ANALYSIS.md", "w") as f:
        f.write("# File Modification Analysis\n\n")
        f.write(f"Analysis of {total_commits} commits from: mcpmark-eval-sii/missing-semester\n\n")
        f.write(f"GitHub Actions files excluded:\n")
        for GitHub_file in sorted(github_actions_files):
            f.write(f"- {GitHub_file}\n")
        
        f.write(f"\n\n## Non-GitHub Actions Files Modified:\n")
        f.write(f"| File Path | Modification Count |\n")
        f.write(f"|-----------|-------------------|\n")
        for file_path, count in sorted_files:
            f.write(f"| {file_path} | {count} |\n")

    print(f"\n✅ Analysis complete! Most frequently modified file: {sorted_files[0][0]}")
    print(f"📁 Results written to ANSWER.md and ANALYSIS.md")

if __name__ == "__main__":
    main()