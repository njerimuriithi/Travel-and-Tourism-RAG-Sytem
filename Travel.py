# %%
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('BAAI/bge-small-en-v1.5')
from numpy import dot
from numpy.linalg import norm
import pandas as pd
import chromadb
import numpy as np

# %%
def normalize_embeddings(embeddings):
  norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
  return (embeddings/norms).tolist()

# %%
Activities_df=pd.read_excel("Activities in Kenya.xlsx")
Activities_df.head()

# %%
Activities_df = Activities_df.drop(columns=["Unnamed: 5","Unnamed: 6","Unnamed: 7"])

# %%
Activities_df = Activities_df.fillna("")

# %%
WildlifeDestinations_df=pd.read_excel("Wildlife Destinations In Kenya.xlsx")
WildlifeDestinations_df.head()

# %%
Activities_df

# %%
Activities_InKenya = []

for _, row in Activities_df.iterrows():

    text = (
        f"{row.get('Destination','')} is an activity "
        f"located at {row.get('Location','')}. "
        f"It belongs to the {row.get('Type','')} category. "
        f"It has a rating of {row.get('Ratings','')}. "
        f"Client review: {row.get('Client Review','')}."
    )

    Activities_InKenya.append({
        "text": text.strip(),
        "source": "Activities"
    })

# %%
Activities_InKenya

# %%
WildlifeDestinations_df = WildlifeDestinations_df.fillna("")
WildlifeDestinations_df.head(50)

# %%
#Wildlife Destinations
WildlifeDestinations_inKenya = []

for _, row in WildlifeDestinations_df.iterrows():

    text = (
        f"{row.get('Destination Name','')} is a wildlife destination "
        f"located at {row.get('Location','')}. "
        f"It belongs to the {row.get('Category','')} category. "
        f"It has a rating of {row.get('Rating','')}. "
        f"Amenities include {row.get('Amenities','')}."
    )

    WildlifeDestinations_inKenya.append({
        "text": text.strip(),
        "source": "Wildlife"
    })

# %%
Holiday_df=pd.read_excel("Holiday Destinations in kenya.xlsx")
Holiday_df.head()

# %%
Holiday_df = Holiday_df.drop(columns=["Amenities","Amenities.1","Amenities.2","Amenities.3"])
Holiday_df = Holiday_df.fillna("")
Holiday_df.replace(",,,", "", inplace=True)
Holiday_df.head(30)

# %%
#Holiday Destinations
HolidayDestinations_InKenya = []

for _, row in Holiday_df.iterrows():

    text = (
        f"{row.get('Name','')} is a holiday destination "
        f"located at {row.get('Location','')}. "
        f"It belongs to the {row.get('Type','')} category. "
        f"It has a rating of {row.get('Rating','')}. "
        f"Amenities: {row.get('All Amenities','')}."
    )

    HolidayDestinations_InKenya.append({
        "text": text.strip(),
        "source": "Holiday"
    })

# %%
kenya_destinations= Activities_InKenya+HolidayDestinations_InKenya+WildlifeDestinations_inKenya
kenya_destinations

# %%
# texts = [doc["text"] for doc in kenya_destinations]
# # def chunk_text(text, chunk_size=300):
# #     words = text.split()
# #     chunks = []

# #     for i in range(0, len(words), chunk_size):
# #         chunk = " ".join(words[i:i+chunk_size])
# #         chunks.append(chunk.strip())

# #     return chunks

# %%
destinations_Text = [doc["text"] for doc in kenya_destinations]
len(destinations_Text)

# %%
const_embeddings = model.encode(destinations_Text).tolist()
len(const_embeddings)


# %%
client = chromadb.PersistentClient(path="./tourism_db")

# %%
ids = [f"doc_{i}" for i in range(len(destinations_Text))]
len(ids)

# %%
collection_name = "Kenya_tourism_Collection"

existing_collections = client.list_collections()

if collection_name in [col.name for col in existing_collections]:
    print("Collection already exists — loading it.")
    collection = client.get_collection(collection_name)
else:
    print("Collection not found — creating and building it.")

    collection = client.create_collection(
        name=collection_name,
        metadata={"description": "Kenya Tourism Destination"}
    )



# %%
collection.add(
    documents=destinations_Text,
    embeddings=const_embeddings,
    ids=ids
 
)

# %%
collection = client.get_collection("Kenya_tourism_Collection")

all_data = collection.get()
all_ids = all_data["ids"]


# %%
collection.count()

# %%
from dotenv import load_dotenv
from groq import Groq
import os

load_dotenv()  

# %%
groq_client = Groq(api_key=os.getenv("API_KEY"))

# %%
def generate_answer(question, retrieved_docs):
  context = "\n\n".join(retrieved_docs)

  system_prompt = """
  You are an expert assistant.
  Answer ONLY with the provided context
  If the answer is not in the context, say:
  "The document does not cointain this information"
  """

  user_prompt = f"""
  context:
  {context}

  Question:
  {question}
  """

  response = groq_client.chat.completions.create(
      model="meta-llama/llama-4-scout-17b-16e-instruct",
      messages= [
          {"role":"system", "content":system_prompt},
          {"role":"user", "content":user_prompt}
      ],
      temperature=0,
      max_tokens=200
  )

  return response.choices[0].message.content

# %%
def ask(question):
  query_embedding = model.encode([question])
  query_embedding = normalize_embeddings(query_embedding)

  results = collection.query(
      query_embeddings=query_embedding,
      n_results=10
  )

  retrieved_docs = results["documents"][0]

  return generate_answer(question, retrieved_docs)

# %%
# answer = ask(" destinations in Maasai Mara")
# print(answer)

# %%



