#!/usr/bin/env python3
"""Test the answer formatting function"""

def format_answer(answer_text):
    """Convert plain text answer into formatted HTML with sections."""
    import re
    
    html_output = ""
    lines = answer_text.split('\n')
    
    section_keywords = ['Definition', 'Explanation', 'Working Principle', 'Working principle',
                       'Examples', 'Applications', 'Advantages', 'Disadvantages', 
                       'Real-world Use Cases', 'Use Cases']
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Check if this line is a section header
        is_header = False
        for keyword in section_keywords:
            if line.lower().startswith(keyword.lower()):
                is_header = True
                # Extract the header text and remove the colon
                header_text = line.rstrip(':').strip()
                html_output += f"<h3>{header_text}</h3>\n"
                break
        
        # If not a header, treat as paragraph
        if not is_header and line:
            # Check if this is a numbered list or bullet point
            if line.startswith(('1.', '2.', '3.', '4.', '5.', '-', '•', '*')):
                # For list items, just add them as paragraphs (can enhance later)
                html_output += f"<p>• {line.lstrip('123456789.-•* ')}</p>\n"
            else:
                html_output += f"<p>{line}</p>\n"
    
    return html_output


# Test with sample answer
sample_answer = """Definition: FIFO (First In First Out) is a search strategy where nodes are explored level by level.

Explanation: In BFS, we start from the root node and explore all neighbors at the present depth level before moving to the next level. This approach uses a queue data structure to maintain the order of exploration. The time complexity is O(V + E) where V is vertices and E is edges.

Working Principle: 1. Initialize a queue and add the start node
2. Mark the start node as visited
3. While queue is not empty:
   - Dequeue a node
   - Process it
   - Enqueue all unvisited neighbors
4. Continue until queue is empty

Examples: 1. Finding shortest path in unweighted graphs
2. Web crawling - exploring web links level by level
3. Social network friend suggestions

Applications: 1. Shortest path algorithms
2. Level-order tree traversal
3. Network routing protocols
4. GPS navigation systems

Advantages: Complete algorithm, Optimal for unweighted graphs, Explores systematically

Disadvantages: High memory usage, Not suitable for weighted graphs, Slow for deep trees

Real-world Use Cases: Google's web crawler uses BFS to explore links, Social media friend suggestions use BFS concepts, Network protocols use BFS for routing"""

print("=" * 60)
print("TESTING ANSWER FORMATTING")
print("=" * 60)
print("\nOriginal Answer:")
print(sample_answer)
print("\n" + "=" * 60)
print("Formatted HTML Output:")
print("=" * 60)
formatted = format_answer(sample_answer)
print(formatted)
print("\n" + "=" * 60)
print("Preview in HTML (simplified):")
print("=" * 60)
# Simple HTML preview
html_preview = f"""
<div style="font-family: Arial; padding: 20px; background: #f9f9f9; max-width: 900px;">
{formatted}
</div>
"""
print(html_preview)
print("\n✅ Formatting test completed!")
