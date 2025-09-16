# Train a tiny TensorFlow model on dummy user-item interaction data
import numpy as np
import tensorflow as tf
import os

os.makedirs('backend/python/model', exist_ok=True)

# Dummy data: 10 users, 15 manga items
num_users = 10
num_items = 15
embedding_dim = 8

# create random "ratings" matrix 
rng = np.random.default_rng(42)
user_ids = np.arange(num_users)
item_ids = np.arange(num_items)

interactions = []
for u in user_ids:
    # each user reads 3-6 items
    items = rng.choice(item_ids, size=rng.integers(3,7), replace=False)
    for it in items:
        interactions.append((u, it, 1.0))

interactions = np.array(interactions)

users = interactions[:,0].astype('int32')
items = interactions[:,1].astype('int32')
ratings = interactions[:,2].astype('float32')

# simple matrix factorization model via embeddings + dot
user_input = tf.keras.layers.Input(shape=(1,), dtype='int32', name='user')
item_input = tf.keras.layers.Input(shape=(1,), dtype='int32', name='item')

user_emb = tf.keras.layers.Embedding(num_users, embedding_dim, name='user_emb')(user_input)
item_emb = tf.keras.layers.Embedding(num_items, embedding_dim, name='item_emb')(item_input)

user_vec = tf.keras.layers.Flatten()(user_emb)
item_vec = tf.keras.layers.Flatten()(item_emb)

dot = tf.keras.layers.Dot(axes=1)([user_vec, item_vec])
out = tf.keras.layers.Activation('sigmoid')(dot)

model = tf.keras.Model(inputs=[user_input, item_input], outputs=out)
model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

model.fit([users, items], ratings, epochs=20, batch_size=8, verbose=2)

model.save('backend/python/model/mf_model')
print('Saved demo model to backend/python/model/mf_model')
