# week 11 final project
import matplotlib.pyplot as plt

# Fake data — you'll replace this with your API data later
labels = ["Category A", "Category B", "Category C", "Category D"]
values = [18, 50, 0, 97]

plt.bar(labels, values)
plt.xlabel("Dream")
plt.ylabel("Quantity")
plt.title("Sample Bar Chart")
plt.tight_layout()
plt.savefig("sample_chart.png")
plt.show()