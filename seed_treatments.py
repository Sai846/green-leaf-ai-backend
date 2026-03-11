from app import create_app
from models import db, DiseaseTreatment

# 15 distinct classes based on the model
TREATMENTS_DATA = [
    # Pepper bell Bacterial spot
    {
        "disease_name": "Pepper bell Bacterial spot",
        "title": "Bactericide Treatment",
        "description": "Apply a copper-based bactericide immediately. Isolate the affected plant to prevent bacterial transmission via splashing water.",
        "icon_type": "water"
    },
    {
        "disease_name": "Pepper bell Bacterial spot",
        "title": "Sanitation",
        "description": "Remove and destroy all infected leaves. Do not compost them, as bacteria can survive in soil debris.",
        "icon_type": "leaf"
    },
    
    # Pepper bell healthy
    {
        "disease_name": "Pepper bell healthy",
        "title": "Keep it up!",
        "description": "Your pepper plant is thriving. Maintain regular watering and ensure it receives 6-8 hours of sunlight daily.",
        "icon_type": "sprout"
    },

    # Potato Early blight
    {
        "disease_name": "Potato Early blight",
        "title": "Fungicide Application",
        "description": "Spray plants with a fungicide containing chlorothalonil or copper early in the morning.",
        "icon_type": "water"
    },
    {
        "disease_name": "Potato Early blight",
        "title": "Crop Rotation",
        "description": "Avoid planting potatoes or tomatoes in the same location next year to break the fungal life cycle.",
        "icon_type": "sprout"
    },

    # Potato Late blight
    {
        "disease_name": "Potato Late blight",
        "title": "Immediate Action",
        "description": "Late blight spreads rapidly. Apply a systemic fungicide immediately. If severe, destroy the entire plant to protect the rest of crop.",
        "icon_type": "leaf"
    },
    {
        "disease_name": "Potato Late blight",
        "title": "Watering Method",
        "description": "Only water at the base of the plant using drip irrigation. Wet foliage provides perfect conditions for the pathogen.",
        "icon_type": "water"
    },

    # Potato healthy
    {
        "disease_name": "Potato healthy",
        "title": "Healthy Crop",
        "description": "Your potato plant looks excellent. Keep monitoring and ensure soil drains well to prevent tuber rot.",
        "icon_type": "sprout"
    },

    # Tomato Bacterial spot
    {
        "disease_name": "Tomato Bacterial spot",
        "title": "Copper Spray",
        "description": "Treat plants with a copper-containing bactericide. Repeat every 7-10 days during cool, humid weather.",
        "icon_type": "water"
    },
    {
        "disease_name": "Tomato Bacterial spot",
        "title": "Leaf Pruning",
        "description": "Prune out infected branches and ensure adequate spacing between plants for maximum airflow.",
        "icon_type": "leaf"
    },

    # Tomato Early blight
    {
        "disease_name": "Tomato Early blight",
        "title": "Remove Lower Leaves",
        "description": "Since fungi splash up from the soil, remove the lowest 12 inches of leaves to prevent soil-bourne spores from reaching the plant.",
        "icon_type": "leaf"
    },
    {
        "disease_name": "Tomato Early blight",
        "title": "Targeted Fungicide",
        "description": "Apply an organic bio-fungicide like Bacillus subtilis to limit fungal reproduction.",
        "icon_type": "water"
    },

    # Tomato Late blight
    {
        "disease_name": "Tomato Late blight",
        "title": "Aggressive Fungal Control",
        "description": "This is highly infectious. Apply protective fungicides containing active copper promptly.",
        "icon_type": "leaf"
    },
    {
        "disease_name": "Tomato Late blight",
        "title": "Destroy Plant Remnants",
        "description": "At the end of the season, do not compost these vines. Burn or throw them away to protect next year's crop.",
        "icon_type": "sprout"
    },

    # Tomato Leaf Mold
    {
        "disease_name": "Tomato Leaf Mold",
        "title": "Humidity Control",
        "description": "This fungus thrives in high humidity. Prune the core of the plant to allow sunlight and a breeze right through the canopy.",
        "icon_type": "sprout"
    },
    {
        "disease_name": "Tomato Leaf Mold",
        "title": "Organic Treatment",
        "description": "Spray baking soda solution (1 tbsp per gallon of water) on leaves to alter the pH and make it inhospitable to mold.",
        "icon_type": "water"
    },

    # Tomato Septoria leaf spot
    {
        "disease_name": "Tomato Septoria leaf spot",
        "title": "Fungicide Spray",
        "description": "Apply a fungicidal spray at the first sign of these tiny brown spots. Reapply after rains.",
        "icon_type": "water"
    },
    {
        "disease_name": "Tomato Septoria leaf spot",
        "title": "Mulching",
        "description": "Add a thick layer of mulch around the base of the tomato to prevent soil splashing onto modern foliage.",
        "icon_type": "sprout"
    },

    # Tomato Two-spotted spider mite
    {
        "disease_name": "Tomato Two-spotted spider mite",
        "title": "Neem Oil",
        "description": "Spray the undersides of leaves thoroughly with neem oil or insecticidal soap to suffocate the mites.",
        "icon_type": "leaf"
    },
    {
        "disease_name": "Tomato Two-spotted spider mite",
        "title": "Water Spray",
        "description": "Mites hate wet conditions. Give your plant a strong blast of water from a hose to physically knock off the webs and mites.",
        "icon_type": "water"
    },

    # Tomato Target Spot
    {
        "disease_name": "Tomato Target Spot",
        "title": "Protective Sprays",
        "description": "Use mancozeb or chlorothalonil-based fungicides on a proactive schedule in humid environments.",
        "icon_type": "water"
    },

    # Tomato Yellow Leaf Curl Virus
    {
        "disease_name": "Tomato Yellow Leaf Curl Virus",
        "title": "Whitefly Control",
        "description": "This virus is transmitted entirely by whiteflies. Use sticky traps and insecticidal sprays to eliminate the vectors.",
        "icon_type": "leaf"
    },
    {
        "disease_name": "Tomato Yellow Leaf Curl Virus",
        "title": "Eradication",
        "description": "Viruses have no cure. Pull out the stunted plant immediately to prevent whiteflies from carrying it to healthy neighbors.",
        "icon_type": "sprout"
    },

    # Tomato mosaic virus
    {
        "disease_name": "Tomato mosaic virus",
        "title": "Tool Sanitation",
        "description": "TMV spreads rapidly via touch. Wash your hands and sterilize all gardening tools (pruners) with bleach before using them.",
        "icon_type": "leaf"
    },
    {
        "disease_name": "Tomato mosaic virus",
        "title": "Remove Affected Plant",
        "description": "The virus is deeply systemic. Uproot the plant entirely, and do not use tobacco products near your tomatoes, as they can carry the virus.",
        "icon_type": "sprout"
    },

    # Tomato healthy
    {
        "disease_name": "Tomato healthy",
        "title": "Keep it up!",
        "description": "Your tomato plant looks fantastic. Keep tying up the vines for support and feeding them with calcium to prevent blossom end rot.",
        "icon_type": "sprout"
    }
]

app = create_app()

with app.app_context():
    print("Clearing existing treatments...")
    db.session.query(DiseaseTreatment).delete()
    
    print("Seeding new specialized treatments...")
    for data in TREATMENTS_DATA:
        new_treatment = DiseaseTreatment(
            disease_name=data['disease_name'],
            title=data['title'],
            description=data['description'],
            icon_type=data['icon_type']
        )
        db.session.add(new_treatment)
    
    db.session.commit()
    print("Successfully seeded database with treatments!")
