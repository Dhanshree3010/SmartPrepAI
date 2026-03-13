with open('ai_notes/generator.py', 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()

print(f'Original file: {len(lines)} lines')

# Truncate at line 962 (0-indexed is 961)
# The answer_doubt function ends at line 962 with the closing parenthesis
truncated = lines[:962]

with open('ai_notes/generator.py', 'w', encoding='utf-8') as f_out:
    f_out.writelines(truncated)
    
print(f'Truncated file: {len(truncated)} lines')
print(f'Last line: {truncated[-1].rstrip()}')
