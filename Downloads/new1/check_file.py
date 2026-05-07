#!/usr/bin/env python3
with open('irrigation_dashboard.py', 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()

print(f"Total lines in file: {len(lines)}")
print("\nFirst 5 lines:")
for i in range(min(5, len(lines))):
    print(f"  Line {i+1}: {lines[i].rstrip()}")

print("\nLines 20-27 (set_page_config):")
for i in range(19, min(27, len(lines))):
    print(f"  Line {i+1}: {lines[i].rstrip()}")

print("\nSearching for 'User Humidity'...")
for i, line in enumerate(lines):
    if 'User Humidity' in line:
        print(f"  Found at line {i+1}: {line.rstrip()}")

print("\nSearching for 'Physics Check'...")
for i, line in enumerate(lines):
    if 'Physics Check' in line or 'physics_check' in line:
        print(f"  Found at line {i+1}: {line.rstrip()}")
