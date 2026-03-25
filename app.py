import streamlit as st
import hashlib
from datetime import datetime
import pandas as pd
from PIL import Image
import io

# ====================== BLOCKCHAIN CLASS ======================
class CustodyBlock:
    def __init__(self, index, timestamp, item_id, from_custodian, to_custodian, notes, photo_hash, prev_hash):
        self.index = index
        self.timestamp = timestamp
        self.item_id = item_id
        self.from_custodian = from_custodian
        self.to_custodian = to_custodian
        self.notes = notes
        self.photo_hash = photo_hash
        self.prev_hash = prev_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        data = f"{self.index}{self.timestamp}{self.item_id}{self.from_custodian}{self.to_custodian}{self.notes}{self.photo_hash}{self.prev_hash}"
        return hashlib.sha256(data.encode()).hexdigest()

class CustodyChain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return CustodyBlock(0, str(datetime.now()), "GENESIS", "System", "System", "Initial Creation", "0", "0")

    def add_custody(self, item_id, from_custodian, to_custodian, notes, photo_hash=""):
        prev_hash = self.chain[-1].hash
        new_block = CustodyBlock(len(self.chain), str(datetime.now()), item_id, from_custodian, to_custodian, notes, photo_hash, prev_hash)
        self.chain.append(new_block)
        return new_block

    def is_valid(self):                     # ← THIS IS THE FUNCTION YOU ASKED ABOUT
        for i in range(1, len(self.chain)):
            if self.chain[i].prev_hash != self.chain[i-1].hash:
                return False
            if self.chain[i].hash != self.chain[i].calculate_hash():
                return False
        return True

    def get_chain_data(self):
        data = []
        for block in self.chain:
            data.append({
                "Block": block.index,
                "Time": block.timestamp,
                "Item ID": block.item_id,
                "From": block.from_custodian,
                "To": block.to_custodian,
                "Notes": block.notes,
                "Photo Hash": block.photo_hash[:10] + "..." if block.photo_hash != "0" else "No Photo",
                "Hash": block.hash[:15] + "..."
            })
        return pd.DataFrame(data)

# ====================== STREAMLIT APP ======================
st.set_page_config(page_title="TamperProof CoC - AI", layout="wide")
st.title("🔒 Group 9 - Tamper-Proof Chain of Custody using AI")

# Initialize the chain (it will be saved in session state so it doesn't reset)
if 'custody_chain' not in st.session_state:
    st.session_state.custody_chain = CustodyChain()

chain = st.session_state.custody_chain

# ------------------- Sidebar: Add New Custody -------------------
st.sidebar.header("Add New Custody Transfer")

item_id = st.sidebar.text_input("Item ID", value="EVIDENCE-001")
from_person = st.sidebar.text_input("From Custodian", value="Police Station")
to_person = st.sidebar.text_input("To Custodian", value="Lab Analyst")
notes = st.sidebar.text_area("Notes / Description", value="Seized package")
photo_file = st.sidebar.file_uploader("Upload Photo of Item (optional)", type=["jpg", "png", "jpeg"])

if st.sidebar.button("➕ Add Custody Transfer"):
    photo_hash = "0"
    if photo_file is not None:
        # Compute hash of the uploaded photo
        image_bytes = photo_file.getvalue()
        photo_hash = hashlib.sha256(image_bytes).hexdigest()
    
    chain.add_custody(item_id, from_person, to_person, notes, photo_hash)
    st.sidebar.success("✅ Custody transfer added successfully!")

# ------------------- Main Area: Show Chain & Verification -------------------
col1, col2 = st.columns([3, 1])

with col1:
    st.subheader("Chain of Custody Records")
    df = chain.get_chain_data()
    st.dataframe(df, use_container_width=True)

with col2:
    st.subheader("Chain Status")
    
    # THIS IS WHERE YOU CALL chain.is_valid()
    if chain.is_valid():
        st.success("✅ CHAIN IS TAMPER-PROOF & VALID")
    else:
        st.error("❌ CHAIN HAS BEEN TAMPERED! Integrity Broken")

    if st.button("🔍 Verify Chain Now"):
        if chain.is_valid():
            st.success("✅ Chain verification passed - No tampering detected")
        else:
            st.error("❌ Tampering detected in the chain!")

# ------------------- AI Part (you can add later) -------------------
st.subheader("AI Tampering Detection")
st.info("Upload the latest photo above → AI will check if the image itself is tampered (coming in next step)")

st.caption("Built with Python + Streamlit | Similar to your Plant Model Project")