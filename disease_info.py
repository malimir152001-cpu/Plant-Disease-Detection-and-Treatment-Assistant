def create_info(symptoms, treatment, prevention):
    return {
        "symptoms": symptoms,
        "treatment": treatment,
        "prevention": prevention
    }


def healthy_info(plant):
    return create_info(
        f"No visible disease symptoms detected in the {plant} leaf.",
        "No disease-specific treatment is recommended based on this prediction.",
        "Maintain balanced nutrition, proper watering, sunlight and regular plant inspection."
    )


DISEASE_INFO = {

    "Apple___Apple_scab": create_info(
        "Dark olive-green or brown spots on leaves and fruit.",
        "Remove infected leaves and consider an approved fungicide if needed.",
        "Improve air circulation and remove fallen infected leaves."
    ),

    "Apple___Black_rot": create_info(
        "Brown leaf spots, fruit rot and branch cankers.",
        "Remove infected branches and damaged fruit.",
        "Maintain orchard sanitation and prune dead branches."
    ),

    "Apple___Cedar_apple_rust": create_info(
        "Bright yellow or orange circular spots on leaves.",
        "Remove heavily infected material and consider an approved fungicide.",
        "Grow resistant varieties and manage nearby alternate host plants."
    ),

    "Apple___healthy": healthy_info("apple"),

    "Blueberry___healthy": healthy_info("blueberry"),

    "Cherry_(including_sour)___Powdery_mildew": create_info(
        "White powdery growth and distorted young leaves.",
        "Remove heavily infected leaves and consider an approved mildew treatment.",
        "Improve ventilation and avoid excessive nitrogen fertilizer."
    ),

    "Cherry_(including_sour)___healthy": healthy_info("cherry"),

    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": create_info(
        "Rectangular gray or brown lesions between leaf veins.",
        "Consider an approved fungicide when disease pressure warrants it.",
        "Rotate crops and use resistant maize varieties."
    ),

    "Corn_(maize)___Common_rust_": create_info(
        "Small reddish-brown pustules on leaf surfaces.",
        "Monitor disease severity and consider an approved fungicide if necessary.",
        "Use resistant varieties and monitor crops regularly."
    ),

    "Corn_(maize)___Northern_Leaf_Blight": create_info(
        "Long cigar-shaped gray-green or brown leaf lesions.",
        "Consider an approved fungicide for severe infections.",
        "Rotate crops, manage crop residue and plant resistant hybrids."
    ),

    "Corn_(maize)___healthy": healthy_info("corn"),

    "Grape___Black_rot": create_info(
        "Brown leaf spots and shriveled black fruit.",
        "Remove infected fruit and consider an approved fungicide.",
        "Remove mummified fruit and improve vineyard ventilation."
    ),

    "Grape___Esca_(Black_Measles)": create_info(
        "Tiger-stripe leaf discoloration and dark fruit spots.",
        "Seek specialist advice for infected vines because no reliable curative treatment exists.",
        "Protect pruning wounds and use healthy planting material."
    ),

    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": create_info(
        "Dark irregular leaf spots and premature leaf fall.",
        "Remove infected plant debris and consider an approved fungicide.",
        "Maintain good airflow and vineyard sanitation."
    ),

    "Grape___healthy": healthy_info("grape"),

    "Orange___Haunglongbing_(Citrus_greening)": create_info(
        "Asymmetric yellow leaf mottling, small fruit and branch decline.",
        "Seek confirmation from an agricultural specialist. No curative treatment is available.",
        "Use certified disease-free plants and manage citrus psyllid vectors."
    ),

    "Peach___Bacterial_spot": create_info(
        "Small dark leaf spots, shot holes and fruit lesions.",
        "Remove severely affected material and seek advice on approved bacterial disease management.",
        "Use resistant varieties and avoid prolonged leaf wetness."
    ),

    "Peach___healthy": healthy_info("peach"),

    "Pepper,_bell___Bacterial_spot": create_info(
        "Water-soaked spots that become dark brown lesions.",
        "Remove severely infected plants and seek advice on approved bacterial disease treatments.",
        "Use disease-free seeds, rotate crops and avoid overhead watering."
    ),

    "Pepper,_bell___healthy": healthy_info("bell pepper"),

    "Potato___Early_blight": create_info(
        "Brown concentric-ring spots, usually on older leaves.",
        "Remove infected foliage and consider an approved fungicide.",
        "Rotate crops and maintain balanced plant nutrition."
    ),

    "Potato___Late_blight": create_info(
        "Water-soaked dark lesions with possible white growth underneath leaves.",
        "Seek prompt agricultural advice and manage infected plants to prevent spread.",
        "Use certified seed potatoes, resistant varieties and avoid prolonged leaf wetness."
    ),

    "Potato___healthy": healthy_info("potato"),

    "Raspberry___healthy": healthy_info("raspberry"),

    "Soybean___healthy": healthy_info("soybean"),

    "Squash___Powdery_mildew": create_info(
        "White powdery patches covering leaves and stems.",
        "Remove heavily infected leaves and consider an approved mildew treatment.",
        "Improve airflow and grow resistant squash varieties."
    ),

    "Strawberry___Leaf_scorch": create_info(
        "Purple or brown spots and scorched leaf edges.",
        "Remove infected foliage and consider an approved fungicide if necessary.",
        "Use healthy planting material and maintain adequate spacing."
    ),

    "Strawberry___healthy": healthy_info("strawberry"),

    "Tomato___Bacterial_spot": create_info(
        "Small dark leaf spots and possible fruit lesions.",
        "Remove severely infected plants and seek advice on bacterial disease management.",
        "Use disease-free seeds and avoid overhead irrigation."
    ),

    "Tomato___Early_blight": create_info(
        "Brown target-shaped spots with concentric rings and yellowing.",
        "Remove infected lower leaves and consider an approved fungicide.",
        "Rotate crops, mulch soil and avoid wetting foliage."
    ),

    "Tomato___Late_blight": create_info(
        "Large dark water-soaked lesions and rapid foliage deterioration.",
        "Seek urgent agricultural advice and manage infected plants to limit spread.",
        "Use resistant varieties and monitor plants during cool, humid conditions."
    ),

    "Tomato___Leaf_Mold": create_info(
        "Yellow patches on upper leaves and olive-colored mold underneath.",
        "Remove affected leaves and consider an approved fungicide.",
        "Reduce humidity and improve greenhouse ventilation."
    ),

    "Tomato___Septoria_leaf_spot": create_info(
        "Small circular spots with gray centers and dark margins.",
        "Remove infected lower leaves and consider an approved fungicide.",
        "Rotate crops, mulch soil and avoid overhead watering."
    ),

    "Tomato___Spider_mites Two-spotted_spider_mite": create_info(
        "Yellow stippling, bronzed leaves and fine webbing.",
        "Consider biological control or an approved insecticidal soap or miticide.",
        "Inspect leaf undersides regularly and reduce plant water stress."
    ),

    "Tomato___Target_Spot": create_info(
        "Brown circular lesions with concentric rings.",
        "Remove infected foliage and consider an approved fungicide.",
        "Improve ventilation, rotate crops and reduce leaf wetness."
    ),

    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": create_info(
        "Upward leaf curling, yellowing and stunted growth.",
        "Remove confirmed infected plants and manage whitefly vectors. No curative treatment exists.",
        "Use resistant varieties and protect plants from whiteflies."
    ),

    "Tomato___Tomato_mosaic_virus": create_info(
        "Mosaic-pattern discoloration, distorted leaves and reduced growth.",
        "Remove confirmed infected plants and disinfect tools. No curative treatment exists.",
        "Use certified seeds, resistant varieties and good tool hygiene."
    ),

    "Tomato___healthy": healthy_info("tomato")
}


def get_disease_info(class_name):
    information = DISEASE_INFO.get(class_name)

    if information is not None:
        return information.copy()

    return {
        "symptoms": "Specific disease information is unavailable.",
        "treatment": "Consult an agricultural specialist for confirmation.",
        "prevention": "Maintain good plant hygiene and inspect plants regularly."
    }


if __name__ == "__main__":
    import json
    from pathlib import Path

    class_path = (
        Path(__file__).resolve().parent
        / "model"
        / "class_names.json"
    )

    with open(class_path, "r") as file:
        class_names = json.load(file)

    missing = [
        name
        for name in class_names
        if name not in DISEASE_INFO
    ]

    extra = [
        name
        for name in DISEASE_INFO
        if name not in class_names
    ]

    print("=" * 50)
    print("PLANTCARE AI - DISEASE KNOWLEDGE BASE")
    print("=" * 50)

    print("Model classes:", len(class_names))
    print("Knowledge base entries:", len(DISEASE_INFO))
    print("Missing classes:", missing)
    print("Extra classes:", extra)

    assert len(class_names) == 38
    assert not missing
    assert not extra

    print("\nAll 38 classes verified successfully!")

    print("\nSample disease information:")

    print(
        json.dumps(
            get_disease_info("Tomato___Early_blight"),
            indent=4
        )
    )

    print("\nDISEASE KNOWLEDGE BASE TEST PASSED!")