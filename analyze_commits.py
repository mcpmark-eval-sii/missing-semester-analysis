#!/usr/bin/env python3
# Script to analyze git history and count file modifications
# Excludes GitHub Actions files (.github directory)

import os
import subprocess
import tempfile
import shutil
from collections import defaultdict

def run_command(cmd, cwd=None):
    """Run a shell command and return the output."""
    try:
        result = subprocess.run(
            cmd, 
            shell=True, 
            capture_output=True, 
            text=True, 
            check=True,
            cwd=cwd
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Command failed: {cmd}")
        print(f"Error: {e.stderr}")
        raise

def clone_repo(repo_url, clone_dir):
    """Clone the repository."""
    print(f"Cloning repository to: {clone_dir}")
    run_command(f"git clone {repo_url} {clone_dir}")
    
def find_github_actions_files(clone_dir):
    """Find all GitHub Actions related files."""
    cmd = f"find {clone_dir} -type f -path '{clone_dir}/.github/*'"
    print(f"Finding GitHub Actions files...")
    files_output = run_command(cmd)
    return files_output.split('\n')

def analyze_commits(repo_dir, num_commits=100, exclude_github_actions=True):
    """Analyze the last n commits and count file modifications.
    
    Args:
        repo_dir: Path to the repository
        num_commits: Number of commits to analyze
        exclude_github_actions: Whether to exclude GitHub Actions files
        
    Returns:
        tuple: (file_modifications, github_actions_files)
    """
    # Get the last N commits
    print(f"Getting the last {num_commits} commits...")
    cmd = f"git log -n {num_commits} --pretty=format:'%H' --no-pager"
    commit_shas = run_command(cmd, cwd=repo_dir).split('\n')
    
    # Find GitHub Actions files to exclude
    github_actions_files = set()
    if exclude_github_actions:
        github_actions_files = set(find_github_actions_files(repo_dir))
        for abs_path in list(github_actions_files):
            # Convert absolute path to relative path
            rel_path = os.path.relpath(abs_path, repo_dir)
            github_actions_files.add(rel_path)
    
    print(f"Found {len(github_actions_files)} GitHub Actions files to exclude")
    
    # Count file modifications
    file_modifications = defaultdict(int)
    
    for i, commit_sha in enumerate(commit_shas, 1):
        # Get files changed in this commit
        cmd = f"git show --name-only {commit_sha}"
        files_output = run_command(cmd, cwd=repo_dir)
        files_changed = []
        
        for line in files_output.split('\n'):
            line = line.strip()
            # Skip empty lines and "commit" markers
            if line and not line.startswith("committed") and not line.startswith("commit "):
                files_changed.append(line)
        
        for file_path in files_changed:
            # Skip if it's a file path (not a status line)
            if file_path.startswith('deleted'):
                continue
                
            # Skip GitHub Actions files
            file_relative = file_path
            if exclude_github_actions and file_relative in github_actions_files:
                continue
            
            file_modifications[file_relative] += 1
        
        if i % 10 == 0 or i == 1:
            print(f"Processed {i}/{num_commits} commits...")
    
    return dict(file_modifications), set(github_actions_files)

def generate_results(file_modifications, github_actions_files, output_file="ANSWER.md"):
    """Generate the answer file."""
    # Sort files by modification count
    sorted_files = sorted(file_modifications.items(), key=lambda x: x[1], reverse=True)
    
    # Generate ANSWER.md
    with open(output_file, "w") as f:
        f.write("# Answer\n\n")
        f.write("\n\nThe file modified most frequently is:\n\n")
        f.write("```text\n")
        if sorted_files:
            f.write(f"{sorted_files[0][0]}\n")
        f.write("```\n\n")
    
    return sorted_files

def main():
    """Main analysis function."""
    print("🔍 Starting file modification analysis...")
    
    # Setup
    repo_url = "git@github.com:mcpmark-eval-sii/missing-semester.git"
    with tempfile.TemporaryDirectory() as temp_dir:
        clone_dir = os.path.join(temp_dir, "missing-semester")
        
        # Clone the repository
        try:
            clone_repo(repo_url, clone_dir)
        except:
            print("❌ Failed to clone. Trying with https URL...")
            repo_url = "https://github.com/mcpmark-eval-sii/missing-semester.git"
            clone_repo(repo_url, clone_dir)
        
        # Analyze commits
        file_modifications, github_actions_files = analyze_commits(
            repo_dir=clone_dir, 
            num_commits=100,
            exclude_github_actions=True
        )
        
        # Generate results
        sorted_files = generate_results(file_modifications, github_actions_files)
        
        # Get the most modified file
        most_modified_file = sorted_files[0][0] if sorted_files else "No files modified"
        modification_count = sorted_files[0][1] if sorted_files else 0
        
        print(f"\n📊 Analysis complete!")
        print(f"📁 Files modified: {len(file_modifications)}")
        print(f"🔠 GitHub Actions files excluded: {len(github_actions_files)}")
        print(f"📈 Most modified file: {most_modified_file}")
        print(f"🔄 Total modifications: {modification_count}")
        
        return most_modified_file

if __name__ == "__main__":
    result = main()
    result