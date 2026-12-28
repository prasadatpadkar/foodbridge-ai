"""Small NLP assistant: TF-IDF similarity between the question and example phrasings."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import make_union

INTENTS = {
    "donate": (["how do i donate food", "i have leftover food", "give away surplus food", "post a donation"],
               "Open Donate, type one sentence such as '40 plates of veg pulao cooked 30 minutes ago in Koramangala', check the fields and publish."),
    "safety": (["is the food safe to donate", "how long can cooked food stay outside", "food safety rules", "can i donate old rice"],
               "Do not leave cooked food at room temperature for more than 2 hours (WHO). Keep it above 60 C or below 5 C, cover it, and discard anything that smells or looks wrong."),
    "match": (["how are ngos matched", "who will collect my food", "how does matching work", "nearest ngo"],
              "NGOs that accept the diet type and can arrive before the collect-before time are scored on distance and capacity."),
    "predict": (["how to reduce food waste in canteen", "how many meals should i cook", "predict surplus", "we cook too much every day"],
                "Use Predict: enter registered diners, the day and conditions. The model estimates how many will eat and suggests how much to cook."),
    "impact": (["what is my impact", "how much co2 did we save", "show meals saved", "environmental benefit"],
               "The Impact page shows collected meals, kilograms of food and an estimated CO2e figure."),
    "sdg": (["what is sdg 12", "which sustainable development goal", "why does food waste matter"],
            "SDG 12 is Responsible Consumption and Production. Target 12.3 aims to halve per-person food waste at retail and consumer level by 2030."),
    "greet": (["hello", "hi there", "good morning", "hey"],
              "Hello! Ask me about donating food, food safety, matching, prediction or impact."),
}
FALLBACK = "I am not sure about that. I can help with donating, food safety, NGO matching, surplus prediction, impact and SDG 12."


class Assistant:
    def __init__(self):
        self.labels, texts = [], []
        for label, (examples, _) in INTENTS.items():
            texts += examples
            self.labels += [label] * len(examples)
        self.vec = make_union(TfidfVectorizer(ngram_range=(1, 2)),
                              TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)))
        self.matrix = self.vec.fit_transform(texts)

    def reply(self, question):
        sims = cosine_similarity(self.vec.transform([question]), self.matrix)[0]
        best = int(sims.argmax())
        if sims[best] < 0.22:
            return {"intent": "unknown", "answer": FALLBACK, "confidence": round(float(sims[best]), 2)}
        label = self.labels[best]
        return {"intent": label, "answer": INTENTS[label][1], "confidence": round(float(sims[best]), 2)}
