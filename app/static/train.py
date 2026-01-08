import numpy as np
import tensorflow as tf
from tensorflow.keras.applications.resnet50 import ResNet50, preprocess_input
from tensorflow.keras.preprocessing import image
import faiss
import os
import aiosqlite
import asyncio
import logging

# Thiết lập logging
logging.basicConfig(level=logging.WARNING, format='%(asctime)s - %(levelname)s - %(message)s')


img_width, img_height, _ = 224, 224, 3

# Khởi tạo 
base_model = ResNet50(weights='imagenet', include_top=False, input_shape=(img_width, img_height, 3))
base_model.trainable = False


model = tf.keras.Sequential([
    base_model,
    tf.keras.layers.GlobalMaxPooling2D()
])

# thêm ảnh
def get_embedding(model, img_path):
    try:
        img = image.load_img(img_path, target_size=(img_width, img_height))
        x = image.img_to_array(img)
        x = np.expand_dims(x, axis=0)
        x = preprocess_input(x)
        embedding = model.predict(x).reshape(-1)
        return embedding
    except Exception as e:
        logging.error(f"Error processing image {img_path}: {e}")
        return None


#  chuẩn hóa 
def normalize_embedding(embedding):
    norm = np.linalg.norm(embedding)
    return embedding / norm


d = 2048  
index = faiss.IndexFlatIP(d)  

# lưu embedding vào SQLite
async def insert_embedding(image_name, embedding, faiss_id, db_conn):
    try:
        await db_conn.execute("INSERT INTO embeddings (image_name, embedding, faiss_id) VALUES (?, ?, ?)",
                              (image_name, embedding.tobytes(), faiss_id))
        await db_conn.commit()
    except Exception as e:
        logging.error(f"Failed to insert embedding for image {image_name}: {e}")


async def process_image(img_name, model, index, db_conn, image_folder):
    img_path = os.path.join(image_folder, img_name)

    
    if not os.path.exists(img_path):
        logging.warning(f"File {img_name} does not exist, skipping...")
        return

    embedding = get_embedding(model, img_path)
    if embedding is not None:
        normalized_embedding = normalize_embedding(embedding)
        
        faiss_id = index.ntotal
        index.add(np.array([normalized_embedding], dtype=np.float32))

        
        await insert_embedding(img_name, normalized_embedding, faiss_id, db_conn)

# Hàm  xử lý tất cả ảnh và lưu trữ embedding
async def main():
    static_dir  = os.path.dirname(os.path.abspath(__file__))

    
    db_path = os.path.join(static_dir, 'image_embeddings.db')
    async with aiosqlite.connect(db_path) as db_conn:
        await db_conn.execute('''
                CREATE TABLE IF NOT EXISTS embeddings (
                    id INTEGER PRIMARY KEY,
                    image_name TEXT,
                    embedding BLOB,
                    faiss_id INTEGER
                )
            ''')
        await db_conn.commit()

        # đường dẫn thư mục ảnh
        current_dir = os.path.dirname(os.path.abspath(__file__))
        image_folder = os.path.join(current_dir, 'laptop_img')

        # image_folder = 'book_img'

        
        image_files = [f for f in os.listdir(image_folder) if f.lower().endswith(('png', 'jpg', 'jpeg', 'webp'))]

        tasks = [process_image(img_name, model, index, db_conn, image_folder) for img_name in image_files]
        await asyncio.gather(*tasks)

        
        faiss_index_path = os.path.join(static_dir, 'faiss_index.bin')
        model_path = os.path.join(static_dir, 'embedding_model.h5')

        faiss.write_index(index, faiss_index_path)
        model.save(model_path)


if __name__ == "__main__":
    asyncio.run(main())
