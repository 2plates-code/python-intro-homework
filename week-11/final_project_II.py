import matplotlib.pyplot as plt

# Fake data — you'll replace this with your API data later
labels = ["Category A", "Category B", "Category C", "Category D"]
values = [42, 78, 31, 55]

plt.bar(labels, values)
plt.xlabel("Category")
plt.ylabel("Count")
plt.title("Sample Bar Chart")
plt.tight_layout()
plt.savefig("sample_chart.png")
plt.show()