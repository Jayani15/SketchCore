import json
import re

from app.database.session import get_db


SUBJECTS = [
    ("sub_uceed_spatial", "Visualization and Spatial Reasoning", "visualization-spatial-reasoning"),
    ("sub_uceed_practical", "Practical and Scientific Knowledge", "practical-scientific-knowledge"),
    ("sub_uceed_observation", "Observation and Design Sensitivity", "observation-design-sensitivity"),
    ("sub_uceed_environment", "Environment and Society", "environment-and-society"),
    ("sub_uceed_logic", "Analytical and Logical Reasoning", "analytical-logical-reasoning"),
    ("sub_uceed_language", "Language and Reading Comprehension", "language-and-comprehension"),
    ("sub_uceed_creativity", "Creativity, Signs and Symbols", "creativity-signs-and-symbols"),
    ("sub_uceed_drawing", "Part B: Drawing", "part-b-drawing"),
    ("sub_uceed_design_aptitude", "Part B: Design Aptitude", "part-b-design-aptitude"),
]


TOPICS = [
    ("top_ortho", "sub_uceed_spatial", "Cube Nets, Cuts and Painted Solids", "cube-nets-cuts-painted-solids", "Unfolding, folding, painted cubes and counting visible faces.", "Track which faces share an edge before folding a net. For a cube cut into n units per edge, corner cubes have three painted faces, edge cubes (not corners) have two, face-centre cubes have one, and interior cubes have none. Draw a small labelled net and rotate it mentally rather than relying on memorised shapes.", 1, "Intermediate", 45),
    ("topic_spatial_transformations", "sub_uceed_spatial", "2D and 3D Transformations", "2d-3d-transformations", "Translate between flat patterns, solids, views and spatial relationships.", "Practise rotating, reflecting, translating and scaling shapes. Keep a fixed reference face or corner, then trace how each feature moves. For composite solids, divide the figure into simple parts and check hidden edges from more than one view.", 2, "Intermediate", 40),
    ("topic_orthographic_isometric", "sub_uceed_spatial", "Orthographic and Isometric Views", "orthographic-isometric-views", "Read front, top and side views and relate them to a three-dimensional object.", "Orthographic views preserve true lengths along the viewing plane but suppress depth. Compare all views together: a feature hidden from the front may be visible from above or the side. Isometric drawings show three axes equally foreshortened; they are not perspective drawings.", 3, "Intermediate", 40),
    ("topic_spatial_rotation", "sub_uceed_spatial", "Rotation, Reflection and Spatial Orientation", "rotation-reflection-orientation", "Track orientation, symmetry, reflection and movement in space.", "Choose one distinctive corner, mark its neighbours, then apply one rotation at a time. Reflection reverses handedness while rotation does not. Use symmetry only after checking whether the object or pattern actually has that symmetry.", 4, "Beginner", 35),
    ("topic_patterns", "sub_uceed_spatial", "Visual Patterns and Spatial Sequences", "visual-patterns-spatial-sequences", "Identify visual rules in sequences, tiling and changing forms.", "Compare position, orientation, count, size, colour and overlap separately. A reliable sequence rule should explain every transition, not just the first pair. For tiling, inspect edge matching, gaps and overlaps.", 5, "Beginner", 35),
    ("top_gear", "sub_uceed_practical", "Everyday Mechanics: Gears, Levers and Pulleys", "everyday-mechanics-gears-levers-pulleys", "Reason about common mechanisms, force, motion and mechanical advantage.", "Two externally meshing gears rotate in opposite directions; a larger driven gear turns more slowly. A lever balances moments (force multiplied by perpendicular distance from the fulcrum). In an ideal pulley, mechanical advantage is the number of rope segments supporting the load.", 1, "Intermediate", 40),
    ("topic_materials", "sub_uceed_practical", "Materials, Properties and Making", "materials-properties-making", "Connect material properties and manufacturing choices to product use.", "Compare strength, stiffness, toughness, flexibility, density, thermal and electrical behaviour, water resistance and end-of-life. Match the property to the design constraint; do not assume one material is universally best.", 2, "Beginner", 35),
    ("topic_physical_science", "sub_uceed_practical", "Light, Optics, Sound and Basic Physics", "light-optics-sound-basic-physics", "Apply school-level scientific principles to familiar objects and phenomena.", "Revise reflection and refraction, shadows, colour mixing, simple circuits, heat transfer, sound and balance. Sketch a ray or force diagram and state what is held constant before calculating.", 3, "Intermediate", 40),
    ("topic_measurement", "sub_uceed_practical", "Measurement, Scale and Estimation", "measurement-scale-estimation", "Estimate dimensions and quantities and use units consistently.", "Use reference lengths and orders of magnitude before calculating. Convert units explicitly, distinguish area from length and volume, and check whether the answer is physically plausible.", 4, "Beginner", 30),
    ("top_color", "sub_uceed_observation", "Observation, Visual Detail and Inference", "observation-visual-detail-inference", "Notice small changes in form, material, use and context, then infer carefully.", "Separate what is directly visible from what you infer. Compare silhouettes, spacing, texture, wear, shadows and orientation. Strong answers use visual evidence and avoid assumptions unsupported by the image.", 1, "Beginner", 35),
    ("topic_design_principles", "sub_uceed_observation", "Form, Function and Design Principles", "form-function-design-principles", "Analyse how shape, affordances and visual organisation influence use.", "Look for affordances, feedback, constraints, hierarchy, contrast, balance and alignment. Explain how each observed choice helps or hinders a particular user and task.", 2, "Intermediate", 40),
    ("topic_colour_perception", "sub_uceed_observation", "Colour, Contrast and Perception", "colour-contrast-perception", "Understand hue, value, saturation, contrast and visual perception.", "Distinguish hue from value (lightness) and saturation (colour intensity). Additive light uses RGB; print commonly uses subtractive CMYK. Check contrast and legibility in context rather than treating colour associations as universal.", 3, "Beginner", 35),
    ("topic_visual_classification", "sub_uceed_observation", "Classification, Comparison and Visual Memory", "classification-comparison-visual-memory", "Group and compare objects by relevant visual or functional properties.", "State the rule used to classify a set, then test every item against it. Useful dimensions include geometry, material, symmetry, purpose, scale and interaction; avoid switching criteria mid-answer.", 4, "Intermediate", 35),
    ("topic_sustainability", "sub_uceed_environment", "Environment, Sustainability and Product Life Cycle", "environment-sustainability-product-life-cycle", "Consider environmental effects from material sourcing through reuse and disposal.", "Compare durability, repair, reuse, recyclability, energy and transport in the complete product life cycle. A single recyclable material does not automatically make a product sustainable.", 1, "Beginner", 35),
    ("topic_inclusive_design", "sub_uceed_environment", "Society, Culture and Inclusive Design", "society-culture-inclusive-design", "Recognise how culture, access and differing needs shape design decisions.", "Identify who is included or excluded by a design. Consider age, ability, language, context, cost and cultural meaning; validate assumptions with the people affected.", 2, "Intermediate", 40),
    ("topic_context_design", "sub_uceed_environment", "Design in Everyday Contexts", "design-in-everyday-contexts", "Relate products and spaces to social, cultural and environmental settings.", "Study how climate, local materials, customs, infrastructure and public behaviour affect use. Explain the context first, then evaluate the design response.", 3, "Beginner", 30),
    ("topic_numerical_reasoning", "sub_uceed_logic", "Numerical Reasoning and Quantitative Aptitude", "numerical-reasoning-quantitative-aptitude", "Work accurately with ratios, percentages, units, areas and simple data.", "Translate words into a small equation or diagram. Estimate the scale of the answer before computing, keep units through each step and use the estimate to catch arithmetic errors.", 1, "Intermediate", 40),
    ("topic_logical_reasoning", "sub_uceed_logic", "Logical Reasoning, Sequences and Constraints", "logical-reasoning-sequences-constraints", "Solve ordering, grouping, deduction and rule-based problems.", "Write down each constraint and distinguish necessary from sufficient conditions. Eliminate impossible cases systematically; check the final arrangement against every clue.", 2, "Intermediate", 40),
    ("topic_data_interpretation", "sub_uceed_logic", "Data Interpretation and Critical Reasoning", "data-interpretation-critical-reasoning", "Read tables and charts, compare quantities and evaluate conclusions.", "Check axes, units, scale and denominator before interpreting a chart. A correlation or visual trend alone does not establish cause; verify that a claim follows from the supplied data.", 3, "Intermediate", 35),
    ("topic_analytical_visual", "sub_uceed_logic", "Analytical Visual Reasoning", "analytical-visual-reasoning", "Combine diagrams, conditions and visual evidence to solve unfamiliar problems.", "Convert verbal conditions into a sketch, table or small set of symbols. Keep the representation simple and update it after each deduction.", 4, "Advanced", 40),
    ("topic_reading_comprehension", "sub_uceed_language", "English Reading Comprehension", "english-reading-comprehension", "Read passages carefully and distinguish stated facts from inference.", "Read for the central claim, supporting evidence, contrast and tone. For each answer, locate the passage evidence; do not add outside assumptions.", 1, "Intermediate", 35),
    ("topic_language_usage", "sub_uceed_language", "Vocabulary, Analogies and Language Usage", "vocabulary-analogies-language-usage", "Build precise vocabulary and interpret relationships between words.", "For an analogy, name the relationship in a short phrase before selecting an option. Use context to resolve unfamiliar words and check that grammar and meaning both fit.", 2, "Beginner", 30),
    ("topic_visual_analogy", "sub_uceed_creativity", "Visual and Verbal Analogies", "visual-verbal-analogies", "Recognise and extend relationships among words, images and forms.", "Describe the transformation from the first pair, then apply the same operation to the second. Check direction, count, scale and orientation rather than matching surface appearance.", 1, "Intermediate", 35),
    ("topic_signs_symbols", "sub_uceed_creativity", "Signs, Symbols, Metaphors and Communication", "signs-symbols-metaphors-communication", "Interpret visual symbols and communicate ideas through simple forms.", "Consider audience, context, convention and ambiguity. A clear symbol communicates its intended meaning quickly while remaining distinguishable from competing interpretations.", 2, "Beginner", 35),
    ("top_persp", "sub_uceed_drawing", "Perspective, Viewpoint and Space", "perspective-viewpoint-space", "Construct scenes using a clear eye level, converging lines and believable depth.", "Place the horizon at the observer's eye level. In one-point perspective, receding lines converge to one vanishing point; in two-point perspective, two horizontal directions converge separately. Keep verticals consistent unless using three-point perspective.", 1, "Intermediate", 50),
    ("topic_proportion", "sub_uceed_drawing", "Proportion, People and Objects", "proportion-people-and-objects", "Draw people and products with readable scale, gesture and proportion.", "Start with the overall gesture and bounding shapes. Compare parts to the whole, align repeated features and show weight-bearing contact. Use a simple human scale reference to keep objects and figures consistent.", 2, "Intermediate", 45),
    ("topic_composition", "sub_uceed_drawing", "Composition, Line Quality, Light and Shading", "composition-line-light-shading", "Organise a drawing and use tone to show form, material and light.", "Plan foreground, middle ground and background before adding detail. Establish one light direction, reserve highlights and group shadows into clear shapes. Vary line weight to distinguish overlap and emphasis.", 3, "Intermediate", 45),
    ("topic_design_problem", "sub_uceed_design_aptitude", "Problem Framing and Human-Centred Design", "problem-framing-human-centred-design", "Understand users, context and constraints before proposing a design response.", "Identify the user, goal, setting and constraints. Reframe the problem around an unmet need, and make the reasoning behind your choices visible rather than jumping to decoration.", 1, "Intermediate", 40),
    ("topic_design_solution", "sub_uceed_design_aptitude", "Ideation, Usability and Design Communication", "ideation-usability-design-communication", "Generate alternatives and communicate a practical, empathetic solution.", "Sketch multiple concepts, compare them against user needs and constraints, then clarify how the selected solution works. Label key interactions and show the user in context.", 2, "Intermediate", 45),
    ("topic_iteration", "sub_uceed_design_aptitude", "Iteration, Prototyping and Evaluation", "iteration-prototyping-evaluation", "Improve ideas through testing, feedback and explicit evaluation criteria.", "Use a quick prototype to test one important assumption. Record what worked, what failed and what you changed. Evaluate usefulness, accessibility, safety and feasibility against the original problem.", 3, "Intermediate", 35),
]


NAT_QUESTIONS = [
    ("top_ortho", "A cube is cut into 4 equal units along each edge. How many small cubes have exactly two painted faces when the outside is painted first?", "24", "Only edge cubes excluding corners have exactly two painted faces: 12(4-2) = 24."),
    ("top_ortho", "A cube is cut into 5 equal units along each edge after all outside faces are painted. How many small cubes have no paint?", "27", "Interior cubes have no painted faces: (5-2)^3 = 27."),
    ("topic_orthographic_isometric", "A rectangular box measures 3 cm by 4 cm by 5 cm. What is its volume in cubic centimetres?", "60", "Volume is length × width × height = 3 × 4 × 5 = 60 cm³."),
    ("topic_spatial_rotation", "A square is rotated 90 degrees clockwise four times. How many degrees has it rotated in total?", "360", "Four quarter-turns make one full turn: 4 × 90 = 360 degrees."),
    ("top_gear", "A 12-tooth gear drives a 36-tooth gear. If the first turns at 90 rpm, what is the driven gear speed in rpm?", "30", "Speed is inversely proportional to tooth count: 90 × 12/36 = 30 rpm."),
    ("top_gear", "A lever balances a 20 N load 0.5 m from the fulcrum. A force is applied 2 m away. What force in newtons balances it?", "5", "Balance moments: 20 × 0.5 = F × 2, so F = 5 N."),
    ("topic_physical_science", "A lamp uses 2 A from a 6 V supply. What is its resistance in ohms?", "3", "Ohm's law gives R = V/I = 6/2 = 3 ohms."),
    ("topic_measurement", "A drawing scale is 1:50. A wall is 8 cm long on the drawing. What is its actual length in metres?", "4", "8 cm × 50 = 400 cm = 4 m."),
    ("topic_numerical_reasoning", "A 1200 rupee product is discounted by 15 percent. What is the sale price in rupees?", "1020", "The discount is 180 rupees, leaving 1200 - 180 = 1020."),
    ("topic_data_interpretation", "A bar chart shows 18, 24 and 30 items in three groups. What is their mean count?", "24", "The mean is (18 + 24 + 30)/3 = 24."),
    ("topic_patterns", "A pattern has 2, 5, 8, 11 dots in successive frames. How many dots are in the next frame?", "14", "The sequence increases by 3 each time; 11 + 3 = 14."),
    ("topic_measurement", "A 2 m by 3 m rectangular sheet has what area in square metres?", "6", "Area is 2 × 3 = 6 m²."),
    ("topic_physical_science", "A 10 cm object is placed 20 cm from a pinhole. Its image is 5 cm high. What is the image distance in centimetres?", "10", "Magnification is image/object height = 5/10 = 1/2, so image distance is 20 × 1/2 = 10 cm."),
]


MSQ_QUESTIONS = [
    ("topic_orthographic_isometric", "Which statements about orthographic views are correct?", ("They show views projected at right angles to a plane.", "They can hide depth information in a single view.", "A top view can reveal features hidden in a front view.", "They always show converging perspective lines."), ("A", "B", "C"), "Orthographic views use parallel projection; multiple views communicate features that a single view may hide."),
    ("topic_spatial_transformations", "Which operations preserve the size and shape of a rigid object?", ("Rotation", "Reflection", "Translation", "Non-uniform scaling"), ("A", "B", "C"), "Rigid motions include rotation, reflection and translation; scaling changes size."),
    ("topic_spatial_rotation", "Which statements about a cube are true?", ("It has 6 faces.", "It has 8 vertices.", "It has 12 edges.", "It has 10 faces."), ("A", "B", "C"), "A cube has 6 faces, 8 vertices and 12 edges."),
    ("top_gear", "Which statements about two externally meshing gears are true?", ("They rotate in opposite directions.", "A larger driven gear turns more slowly at the same tooth contact speed.", "The ratio of rotational speeds is inverse to the tooth-count ratio.", "Both gears must rotate at the same rpm."), ("A", "B", "C"), "External gears reverse direction and rotational speed is inversely proportional to tooth count."),
    ("top_gear", "Which statements about an ideal first-class lever are true?", ("The fulcrum lies between effort and load.", "Moment depends on force and perpendicular distance.", "A longer effort arm can reduce required effort.", "The lever creates energy."), ("A", "B", "C"), "A lever exchanges force and distance; it does not create energy."),
    ("topic_colour_perception", "Which statements about colour models are correct?", ("RGB is an additive light model.", "CMYK is commonly used for process printing.", "Value describes lightness or darkness.", "RGB is the standard subtractive model for ink."), ("A", "B", "C"), "RGB describes additive light; CMYK is subtractive printing. Value refers to lightness."),
    ("topic_sustainability", "Which choices can reduce a product's environmental impact across its life cycle?", ("Designing for repair.", "Reducing unnecessary material.", "Planning for reuse or recycling.", "Making a disposable product harder to separate."), ("A", "B", "C"), "Repair, material efficiency and end-of-life planning can help; difficult separation obstructs recovery."),
    ("topic_inclusive_design", "Which are useful inclusive-design practices?", ("Testing with users with varied abilities.", "Providing more than one way to access essential information.", "Checking reach, readability and interaction demands.", "Assuming one solution suits every context."), ("A", "B", "C"), "Inclusive design considers varied users, abilities and contexts rather than assuming a single norm."),
    ("topic_data_interpretation", "Which checks help avoid misleading chart interpretations?", ("Read the axis labels and units.", "Check whether the axis starts at zero when comparing bar lengths.", "Check the denominator behind percentages.", "Assume a correlation proves causation."), ("A", "B", "C"), "Labels, scales and denominators matter; correlation alone does not prove causation."),
    ("topic_logical_reasoning", "Which habits support reliable constraint-based reasoning?", ("Record each constraint.", "Check a candidate against every condition.", "Eliminate only cases that contradict a stated rule.", "Choose the first plausible answer without checking."), ("A", "B", "C"), "Explicit constraints and verification prevent unsupported assumptions."),
    ("topic_reading_comprehension", "Which are sound reading-comprehension strategies?", ("Distinguish a stated fact from an inference.", "Use evidence from the passage.", "Consider the author's contrast and tone.", "Replace passage evidence with personal opinion."), ("A", "B", "C"), "Answers should follow the passage and its reasoning, not unsupported personal assumptions."),
    ("topic_visual_analogy", "Which features can be compared when solving a visual analogy?", ("Orientation", "Number of elements", "Position and transformation", "Colour alone, regardless of structure."), ("A", "B", "C"), "Check structural transformations such as orientation, count and position rather than superficial similarity."),
    ("topic_design_principles", "Which observations can help evaluate a product's usability?", ("Whether controls suggest how to use them.", "Whether feedback follows an action.", "Whether important information is visually legible.", "Whether decoration hides the primary control."), ("A", "B", "C"), "Affordances, feedback and legibility support use; hiding controls can obstruct it."),
    ("topic_physical_science", "Which statements about light are correct?", ("A plane mirror produces reflection.", "A shadow forms when an object blocks light.", "White light can be dispersed into a spectrum.", "A shadow always has the object's colour."), ("A", "B", "C"), "Mirrors reflect light, opaque objects cast shadows, and dispersion separates wavelengths."),
]


MCQ_QUESTIONS = [
    ("topic_patterns", "A sequence of shapes adds one side each time: triangle, square, pentagon. What is next?", ("Hexagon", "Heptagon", "Circle", "Octagon"), "A", "The side count increases from 3 to 4 to 5; the next polygon has 6 sides."),
    ("topic_orthographic_isometric", "Which view most directly shows the height and width of an object?", ("Front view", "Top view", "Plan view", "Bottom view"), "A", "The front view conventionally shows width and height."),
    ("topic_spatial_rotation", "A shape is reflected in a vertical mirror. Which property changes?", ("Left-right orientation", "Area", "Side lengths", "Number of vertices"), "A", "Reflection reverses handedness while preserving dimensions and area."),
    ("topic_spatial_transformations", "Which transformation turns a shape around a fixed point without changing its size?", ("Rotation", "Translation", "Stretch", "Shear"), "A", "Rotation turns a shape around a fixed point and preserves its dimensions."),
    ("top_ortho", "How many faces meet at each vertex of a cube?", ("2", "3", "4", "6"), "B", "Three square faces meet at every cube vertex."),
    ("topic_measurement", "A 1:100 drawing shows a 7 cm length. What is the real length?", ("70 cm", "7 m", "70 m", "700 m"), "B", "7 cm × 100 = 700 cm = 7 m."),
    ("top_gear", "Two external gears mesh. Gear A turns clockwise. Which direction does gear B turn?", ("Clockwise", "Counter-clockwise", "It does not turn", "Direction cannot be determined"), "B", "External meshing gears rotate in opposite directions."),
    ("top_gear", "A 10-tooth gear drives a 30-tooth gear. Relative to the driver, the driven gear turns at what speed?", ("One-third", "Three times", "The same speed", "Nine times"), "A", "The driven speed is inversely proportional to its tooth count: 10/30 = 1/3."),
    ("topic_physical_science", "Which change most directly increases the size of a pinhole-camera image?", ("Move the screen farther from the pinhole.", "Move the object farther from the pinhole.", "Make the screen smaller.", "Turn off the light source."), "A", "Image size increases with image distance for a fixed object distance."),
    ("topic_physical_science", "Which colour model is additive?", ("RGB", "CMYK", "RYB pigment model", "Grayscale ink"), "A", "RGB combines emitted red, green and blue light additively."),
    ("topic_colour_perception", "Which colour dimension describes how light or dark a colour appears?", ("Value", "Hue", "Chroma", "Opacity"), "A", "Value refers to lightness or darkness."),
    ("topic_design_principles", "A button appears pressed immediately after a user taps it. This is an example of:", ("Feedback", "Symmetry", "Scale", "Texture"), "A", "Feedback communicates the result of an interaction."),
    ("topic_design_principles", "What is the main purpose of visual hierarchy in a poster?", ("Guide attention to information in order of importance.", "Make every element equally prominent.", "Remove all contrast.", "Increase the amount of text."), "A", "Hierarchy prioritises information and helps guide the viewer's attention."),
    ("topic_visual_classification", "Which item does not belong with cube, sphere and cylinder when grouping by polyhedron?", ("Cone", "Tetrahedron", "Prism", "Pyramid"), "A", "A cone has a curved surface and is not a polyhedron; the others are polyhedra."),
    ("topic_sustainability", "Which product feature most directly supports repairability?", ("Replaceable fasteners and parts.", "Permanent adhesive over every joint.", "A sealed single-use casing.", "Mixed materials that cannot be separated."), "A", "Replaceable parts and accessible fasteners make repair easier."),
    ("topic_inclusive_design", "Which change best supports a person with low vision reading a sign?", ("Increase contrast and use legible type.", "Use smaller decorative lettering.", "Put text over a busy image.", "Communicate only through colour."), "A", "Contrast and legibility improve readability; colour alone is not an accessible cue."),
    ("topic_context_design", "Why should a designer study the setting where a product will be used?", ("Use conditions and local context affect whether the design works.", "Context never changes product use.", "Only the product's colour matters.", "It removes the need to identify users."), "A", "Climate, practices, resources and users influence whether a solution is appropriate."),
    ("topic_numerical_reasoning", "What is 25% of 240?", ("40", "50", "60", "80"), "C", "One quarter of 240 is 60."),
    ("topic_numerical_reasoning", "Two quantities are in the ratio 2:3 and total 25. What is the larger quantity?", ("10", "12", "15", "18"), "C", "The total is 5 parts, so each part is 5 and the larger is 3 × 5 = 15."),
    ("topic_logical_reasoning", "All prototypes are models. Some models are made of paper. Which statement must be true?", ("All prototypes are paper.", "Some prototypes are paper.", "Every prototype is a model.", "No model is a prototype."), "C", "The first premise states that all prototypes are models."),
    ("topic_data_interpretation", "A chart's vertical axis begins at 90 rather than zero. What should you do when comparing bar lengths?", ("Check the scale because differences may look exaggerated.", "Assume the bars show exact percentages.", "Ignore the axis labels.", "Treat the bars as equal."), "A", "A truncated axis can visually exaggerate differences."),
    ("topic_reading_comprehension", "A passage says a design 'may reduce waste when users repair it'. Which conclusion is best supported?", ("Repair can reduce waste under some conditions.", "Repair always eliminates all waste.", "Users never replace products.", "The design is recyclable in every location."), "A", "The statement is conditional and does not support absolute claims."),
    ("topic_language_usage", "Choose the closest meaning of 'durable' in a product description.", ("Long-lasting", "Decorative", "Transparent", "Portable"), "A", "Durable means able to withstand use over time; long-lasting is closest."),
    ("topic_visual_analogy", "A small arrow points upward; its analogue is a large arrow pointing upward. What feature is preserved?", ("Direction", "Scale", "Colour", "Position"), "A", "Direction remains unchanged while scale differs."),
    ("topic_signs_symbols", "A universally recognisable emergency exit sign should prioritise:", ("Clear, quickly understood visual communication.", "Complex decorative detail.", "A paragraph of instructions.", "A meaning that depends on one language."), "A", "Wayfinding symbols should communicate quickly across language differences."),
    ("top_persp", "In one-point perspective, which lines converge at the vanishing point?", ("Lines receding directly away from the viewer.", "All vertical edges.", "All horizontal edges.", "Lines parallel to the picture plane."), "A", "Only the receding direction converges in one-point perspective."),
    ("topic_proportion", "In a scene drawing, which is the best first step for placing a person and furniture?", ("Block in their overall size and position.", "Add tiny surface textures.", "Shade every area dark.", "Draw details before composition."), "A", "Simple bounding shapes establish proportion and composition before detail."),
]

NAT_QUESTIONS_PAPER_2 = [
    ("top_ortho", "A cube is painted on every outside face and cut into 7 equal units along each edge. How many small cubes have exactly two painted faces?", "60", "There are 12 edges, each with 7 - 2 non-corner cubes: 12 × 5 = 60."),
    ("top_ortho", "A cube is cut into 6 equal units along each edge after its outside is painted. How many small cubes have no paint?", "64", "Only interior cubes are unpainted: (6 - 2)^3 = 64."),
    ("topic_orthographic_isometric", "A rectangular package is 2 cm wide, 5 cm deep and 7 cm high. What is its volume in cubic centimetres?", "70", "Volume is width × depth × height: 2 × 5 × 7 = 70 cm³."),
    ("topic_measurement", "A rectangle is 9 cm long and 4 cm wide. What is its perimeter in centimetres?", "26", "Perimeter is 2 × (9 + 4) = 26 cm."),
    ("top_gear", "An 18-tooth gear drives a 54-tooth gear. If the driver turns at 150 rpm, what is the driven gear speed in rpm?", "50", "Speed is inversely proportional to tooth count: 150 × 18/54 = 50 rpm."),
    ("top_gear", "A 24 N load is 0.25 m from a fulcrum. What effort at 1.5 m balances it, in newtons?", "4", "Balance moments: 24 × 0.25 = F × 1.5, so F = 4 N."),
    ("topic_measurement", "A drawing uses a scale of 1:25. A table is 16 cm long on the drawing. What is its actual length in metres?", "4", "16 cm × 25 = 400 cm = 4 m."),
    ("topic_numerical_reasoning", "A 400 rupee item is discounted by 35 percent. What is the discount in rupees?", "140", "The discount is 0.35 × 400 = 140 rupees."),
    ("topic_data_interpretation", "Three groups contain 17, 23 and 32 objects. What is the mean number of objects per group?", "24", "The mean is (17 + 23 + 32)/3 = 24."),
    ("topic_measurement", "A rectangular floor is 6 m long and 4 m wide. What is its area in square metres?", "24", "Area is length × width: 6 × 4 = 24 m²."),
    ("topic_spatial_rotation", "A triangle is rotated 120 degrees clockwise three times. What is the total rotation in degrees?", "360", "Three rotations of 120 degrees make one full turn: 3 × 120 = 360 degrees."),
    ("topic_physical_science", "A device draws 3 A from a 12 V supply. What is its resistance in ohms?", "4", "Ohm's law gives resistance R = V/I = 12/3 = 4 ohms."),
    ("topic_numerical_reasoning", "Two quantities are in the ratio 2:5 and have a total of 42. What is the larger quantity?", "30", "There are 7 equal parts; each is 42/7 = 6, so the larger quantity is 5 × 6 = 30."),
    ("topic_measurement", "A rectangular card measures 8 cm by 3 cm. What is its area in square centimetres?", "24", "Area is 8 × 3 = 24 cm²."),
]

MSQ_QUESTIONS_PAPER_2 = [
    ("topic_spatial_rotation", "Which statements about reflection are correct?", ("A reflection reverses handedness.", "A reflection preserves distances between points.", "A reflection preserves the shape's area.", "A reflection always changes the shape's size."), ("A", "B", "C"), "Reflection reverses orientation while preserving distances, size and area."),
    ("topic_orthographic_isometric", "Which statements about isometric drawings are correct?", ("The three principal axes are equally foreshortened.", "Parallel edges remain parallel.", "They can communicate three dimensions on a flat page.", "All receding edges converge to one vanishing point."), ("A", "B", "C"), "Isometric drawings use parallel projection rather than perspective convergence."),
    ("top_ortho", "Which statements about a cube are correct?", ("It has 6 square faces.", "It has 12 edges.", "It has 8 vertices.", "It has 10 vertices."), ("A", "B", "C"), "A cube has 6 faces, 12 edges and 8 vertices."),
    ("topic_physical_science", "Which statements about a pinhole camera are correct?", ("The image is inverted.", "A smaller aperture can make the image dimmer.", "Image size depends on object and screen distances.", "The image is always upright."), ("A", "B", "C"), "A pinhole camera forms an inverted image; brightness and scale depend on the setup."),
    ("top_gear", "Which statements about a simple pulley system are correct?", ("A fixed pulley can change the direction of effort.", "An ideal movable pulley can reduce the required effort.", "Supporting rope segments affect ideal mechanical advantage.", "A pulley creates energy."), ("A", "B", "C"), "Pulleys trade distance for force and do not create energy."),
    ("topic_materials", "Which properties are useful when selecting a material for a reusable water bottle?", ("Suitability for repeated contact with water.", "Resistance to expected impacts.", "Ease of cleaning and maintenance.", "Choosing solely by its colour."), ("A", "B", "C"), "Material choice should address use, durability and maintenance, not appearance alone."),
    ("topic_inclusive_design", "Which practices can improve the accessibility of public wayfinding?", ("Use readable type and sufficient contrast.", "Pair colour cues with labels or symbols.", "Test signs at realistic viewing distances.", "Place essential directions only on the floor."), ("A", "B", "C"), "Readable, redundant cues tested in context help more people find their way."),
    ("topic_sustainability", "Which design choices can support a longer product life?", ("Make common wear parts replaceable.", "Provide access to repair information.", "Use durable materials suited to the task.", "Seal every component permanently without need."), ("A", "B", "C"), "Repairability and fit-for-purpose durability can extend useful life."),
    ("topic_data_interpretation", "Which statements about averages are correct?", ("The mean uses the sum divided by the number of values.", "An extreme value can affect the mean.", "The median is the middle value after sorting.", "The mean must equal one of the observed values."), ("A", "B", "C"), "The mean can be shifted by extreme observations and need not be an observed value."),
    ("topic_reading_comprehension", "Which approaches support a text-based inference?", ("Identify the relevant passage evidence.", "Distinguish implication from an explicitly stated fact.", "Check that the conclusion does not exceed the evidence.", "Use outside assumptions to replace the passage."), ("A", "B", "C"), "A sound inference stays within the evidence and distinguishes what is implied from what is stated."),
    ("top_persp", "Which statements about perspective drawing are correct?", ("The horizon line represents the viewer's eye level.", "In one-point perspective, one receding direction converges.", "Verticals usually remain vertical in one-point perspective.", "The horizon line always lies at the bottom of the page."), ("A", "B", "C"), "Eye level depends on viewpoint; it is not fixed to the bottom of a page."),
    ("topic_colour_perception", "Which statements about colour are correct?", ("Hue names a colour family.", "Saturation describes colour intensity.", "Value describes lightness or darkness.", "Hue and value mean exactly the same thing."), ("A", "B", "C"), "Hue, saturation and value describe different colour dimensions."),
    ("topic_design_principles", "Which choices can make an interface control easier to understand?", ("Use a label that names its action.", "Provide feedback after activation.", "Keep its appearance consistent with its role.", "Hide the control's result from the user."), ("A", "B", "C"), "Clear labels, feedback and consistent affordances improve usability."),
    ("topic_proportion", "Which steps help establish believable proportions in a scene drawing?", ("Block in large shapes before details.", "Compare parts against an overall reference.", "Check the figure against nearby objects for scale.", "Add texture before placing the main forms."), ("A", "B", "C"), "Large shapes and relative scale should be established before surface detail."),
    ("topic_context_design", "Which factors should be considered when designing a public service for a community?", ("Local language and communication needs.", "The setting and available infrastructure.", "Different user abilities and circumstances.", "Assuming every community has identical routines."), ("A", "B", "C"), "Context, infrastructure and varied users shape whether a service is appropriate."),
]

MCQ_QUESTIONS_PAPER_2 = [
    ("topic_patterns", "A sequence repeats red, blue, blue, red, blue, blue. Which colour is next?", ("Red", "Blue", "Green", "Cannot be determined"), "A", "The three-colour cycle is red, blue, blue; the next item starts the cycle."),
    ("topic_orthographic_isometric", "Which orthographic view shows the width and depth of an object?", ("Top view", "Front view", "Side view", "Perspective view"), "A", "The top view shows the object's width and depth."),
    ("topic_spatial_rotation", "A shape is rotated 180 degrees in its plane. Which property is preserved?", ("Distances and area", "Left-right handedness is reversed", "Every point changes its distance from the centre", "The shape doubles in size"), "A", "Rotation preserves distances and area and does not reverse handedness."),
    ("topic_spatial_transformations", "A shape is enlarged equally in every direction by a scale factor of 2. What happens to its area?", ("It becomes four times as large.", "It becomes twice as large.", "It stays the same.", "It becomes eight times as large."), "A", "Area scales by the square of the linear factor: 2² = 4."),
    ("top_ortho", "How many edges does a rectangular box have?", ("12", "6", "8", "16"), "A", "A rectangular prism has 4 edges on each of 3 pairs of parallel faces, for 12 total."),
    ("topic_measurement", "A 1:20 model shows a 5 cm-wide object. What is the actual width?", ("1 m", "25 cm", "10 m", "4 cm"), "A", "5 cm × 20 = 100 cm = 1 m."),
    ("top_gear", "Two external gears mesh. If the first turns counter-clockwise, how does the second turn?", ("Clockwise", "Counter-clockwise", "It remains stationary.", "Direction depends only on gear size."), "A", "Two externally meshing gears rotate in opposite directions."),
    ("top_gear", "A 15-tooth gear drives a 45-tooth gear. How fast does the driven gear turn relative to the driver?", ("One-third as fast", "Three times as fast", "At the same speed", "Nine times as fast"), "A", "The speed ratio is inverse to tooth count: 15/45 = 1/3."),
    ("topic_physical_science", "A plane mirror forms an image that is:", ("Virtual and the same size as the object.", "Real and inverted vertically.", "Real and larger than the object.", "Virtual and always smaller."), "A", "A plane mirror produces a virtual, upright image of equal size."),
    ("topic_physical_science", "Which material is the best electrical insulator for a tool handle?", ("Dry rubber", "Copper", "Aluminium", "Steel"), "A", "Dry rubber is an electrical insulator; the metals listed are conductors."),
    ("topic_colour_perception", "Which pair is complementary on a traditional colour wheel?", ("Blue and orange", "Blue and green", "Yellow and orange", "Red and orange"), "A", "Blue and orange lie opposite each other on a traditional colour wheel."),
    ("topic_design_principles", "A progress indicator changes after each step in a form. What usability principle does it provide?", ("Feedback", "Symmetry", "Texture", "Scale"), "A", "The changing indicator communicates the result and progress of the user's actions."),
    ("topic_design_principles", "Which layout choice most clearly establishes a heading as more important than body text?", ("Use stronger size and weight contrast.", "Make every line the same size.", "Reduce the heading's contrast.", "Place unrelated decoration over it."), "A", "Clear size and weight contrast creates visual hierarchy."),
    ("topic_visual_classification", "Which object is not a polyhedron?", ("Sphere", "Cube", "Triangular prism", "Pyramid"), "A", "A sphere has a curved surface and no polygonal faces, so it is not a polyhedron."),
    ("topic_sustainability", "Which packaging choice is most likely to make material recovery easier?", ("Use a clearly separable single material.", "Permanently bond several incompatible materials.", "Add an unnecessary inner layer.", "Mix materials without identifying them."), "A", "Separating a simple material stream can make reuse or recycling easier."),
    ("topic_inclusive_design", "Which change best helps a person who cannot distinguish red from green use a status display?", ("Add distinct labels or shapes as well as colour.", "Use red and green alone.", "Make all status marks smaller.", "Remove the status text."), "A", "Redundant text or shape cues do not rely on colour perception alone."),
    ("topic_context_design", "Why should a designer observe people using an existing public water tap?", ("To understand real tasks, obstacles and context.", "To avoid considering user needs.", "To make all taps look identical.", "To replace testing with assumptions."), "A", "Observation reveals actual user behaviour and constraints in context."),
    ("topic_numerical_reasoning", "What is 18% of 250?", ("45", "36", "50", "55"), "A", "0.18 × 250 = 45."),
    ("topic_numerical_reasoning", "A mixture uses a 3:2 ratio of blue to white pigment and totals 25 units. How many units are blue?", ("15", "10", "12", "20"), "A", "There are 5 parts total; each is 5 units, so blue is 3 × 5 = 15."),
    ("topic_logical_reasoning", "All squares are rectangles. Which statement must be true?", ("Every square is a rectangle.", "Every rectangle is a square.", "No square has equal sides.", "Some rectangles cannot have four sides."), "A", "The statement is directly given; the reverse implication does not follow."),
    ("topic_data_interpretation", "A chart shows 40 units in one year and 50 in the next. What is the percentage increase?", ("25%", "10%", "20%", "125%"), "A", "The increase is 10 on a base of 40: 10/40 × 100 = 25%."),
    ("topic_reading_comprehension", "A passage says a material is 'often reused when local facilities are available.' Which conclusion is supported?", ("Reuse depends partly on local facilities.", "The material is reused everywhere.", "Reuse is impossible.", "Facilities have no effect."), "A", "The statement explicitly makes reuse conditional on the availability of facilities."),
    ("topic_language_usage", "Choose the word closest in meaning to 'legible' when describing a sign.", ("Readable", "Durable", "Flexible", "Portable"), "A", "Legible means clear enough to read."),
    ("topic_visual_analogy", "A square becomes a square twice as wide while keeping its proportions. Which feature changes?", ("Scale", "Number of corners", "Basic shape", "Right angles"), "A", "The square remains the same shape but changes in scale."),
    ("topic_signs_symbols", "Which symbol is clearest for a restroom direction sign in a multilingual station?", ("A familiar pictogram with a directional arrow.", "A long sentence in one language.", "An abstract pattern with no legend.", "A colour patch without context."), "A", "A familiar pictogram and arrow communicate direction without relying only on language."),
    ("top_persp", "In two-point perspective, the two sets of horizontal edges typically converge toward:", ("Two vanishing points on the horizon.", "One point below the page.", "A single point in the centre only.", "No points because edges are curved."), "A", "Two horizontal directions converge to separate vanishing points."),
    ("topic_proportion", "When drawing a seated person, what is the most useful first mark?", ("The overall gesture and placement.", "Every finger in detail.", "A texture pattern on clothing.", "The darkest shadow only."), "A", "Gesture and placement establish pose and composition before detail."),
    ("topic_design_solution", "A prototype is tested with users and reveals that a control is hard to reach. What is the best next step?", ("Revise the control placement and test again.", "Ignore the feedback.", "Add decoration without changing reach.", "Conclude that all users have the same reach."), "A", "Use test evidence to iterate on the identified accessibility problem."),
]


def _lesson_with_resources(slug, lesson):
    query = re.sub(r"[-_]+", "+", slug)
    return (
        f"{lesson}\n\n"
        "### Study resources\n"
        "- [Official UCEED syllabus](https://www.uceed.iitb.ac.in/2027/syllabus.html)\n"
        "- [Official question-paper pattern and previous papers](https://www.uceed.iitb.ac.in/2027/question-paper.html)\n"
        f"- [YouTube lessons: UCEED {query}](https://www.youtube.com/results?search_query=UCEED+{query})"
    )


def _ensure_question(conn, question_id, topic_id, question_type, statement, correct_answer, explanation, marks_positive, marks_negative, options=None):
    conn.execute(
        """
        INSERT INTO questions
            (id, topic_id, question_type, statement, correct_answer, marks_positive, marks_negative,
             explanation, difficulty, is_pyq, is_verified)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Medium', 0, 1)
        ON CONFLICT(id) DO UPDATE SET
            topic_id=excluded.topic_id, question_type=excluded.question_type,
            statement=excluded.statement, correct_answer=excluded.correct_answer,
            marks_positive=excluded.marks_positive, marks_negative=excluded.marks_negative,
            explanation=excluded.explanation, is_pyq=0, is_verified=1;
        """,
        (question_id, topic_id, question_type, statement, correct_answer, marks_positive, marks_negative, explanation),
    )
    if options is not None:
        conn.execute("DELETE FROM question_options WHERE question_id = ?;", (question_id,))
        for index, option in enumerate(options):
            identifier, text, is_correct = option
            conn.execute(
                """
                INSERT INTO question_options
                    (id, question_id, option_identifier, option_text, is_correct, order_index)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (f"{question_id}_option_{identifier}", question_id, identifier, text, int(is_correct), index + 1),
            )


def _ensure_mock_test(conn, exam_id, pattern_id, test_id, paper_number, question_ids):
    title = f"UCEED Full-Length Practice — Paper {paper_number} (2027 Pattern)"
    conn.execute(
        """
        INSERT INTO mock_tests
            (id, exam_id, pattern_id, title, description, instructions, duration_minutes, total_marks, is_published)
        VALUES (?, ?, ?, ?, ?, ?, 180, 300, 1)
        ON CONFLICT(id) DO UPDATE SET
            exam_id=excluded.exam_id, pattern_id=excluded.pattern_id, title=excluded.title,
            description=excluded.description, instructions=excluded.instructions,
            duration_minutes=180, total_marks=300, is_published=1;
        """,
        (
            test_id,
            exam_id,
            pattern_id,
            title,
            "Original practice questions arranged in the official UCEED 2027 structure. Part A: 57 objective questions, 200 marks, 120 minutes. Part B: sketching and design aptitude, 100 marks, 60 minutes.",
            "This is an original PrepFaster practice paper, not an official IIT paper. Part A: 14 NAT, 15 MSQ and 28 MCQ questions (120 minutes, 200 marks). Part B: one sketching and one design aptitude prompt (60 minutes, 100 marks). Part B responses are self-reviewed with practice rubrics; they are not automatically graded.",
        ),
    )
    existing_count = conn.execute(
        """
        SELECT COUNT(*) AS count
        FROM mock_test_questions mtq
        JOIN mock_test_sections mts ON mtq.mock_test_section_id = mts.id
        WHERE mts.mock_test_id = ?;
        """,
        (test_id,),
    ).fetchone()["count"]
    expected_count = sum(len(ids) for ids in question_ids.values())
    if existing_count == expected_count:
        return

    conn.execute("DELETE FROM mock_test_sections WHERE mock_test_id = ?;", (test_id,))
    sections = [
        (f"{test_id}_part_a", "Part A: NAT, MSQ and MCQ", 120, 1),
        (f"{test_id}_part_b", "Part B: Sketching and Design Aptitude", 60, 2),
    ]
    for section_id, name, duration, order in sections:
        conn.execute(
            """
            INSERT INTO mock_test_sections (id, mock_test_id, name, duration_minutes, order_index)
            VALUES (?, ?, ?, ?, ?);
            """,
            (section_id, test_id, name, duration, order),
        )

    section_for_type = {
        "NAT": f"{test_id}_part_a",
        "MSQ": f"{test_id}_part_a",
        "MCQ": f"{test_id}_part_a",
        "SUBJECTIVE": f"{test_id}_part_b",
    }
    expected_by_type = {"NAT": 14, "MSQ": 15, "MCQ": 28, "SUBJECTIVE": 2}
    for question_type, ids in question_ids.items():
        if len(ids) != expected_by_type[question_type]:
            raise RuntimeError(
                f"UCEED Paper {paper_number} needs {expected_by_type[question_type]} "
                f"{question_type} questions; got {len(ids)}."
            )
        for order_index, question_id in enumerate(ids, 1):
            positive = 50 if question_type == "SUBJECTIVE" else (3 if question_type == "MCQ" else 4)
            negative = 0.71 if question_type == "MCQ" else (-1 if question_type == "MSQ" else 0)
            conn.execute(
                """
                INSERT INTO mock_test_questions
                    (id, mock_test_section_id, question_id, question_order, custom_marks_positive, custom_marks_negative)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (
                    f"{test_id}_{question_type.lower()}_{order_index:02}",
                    section_for_type[question_type],
                    question_id,
                    order_index,
                    positive,
                    negative,
                ),
            )


def ensure_uceed_content(conn=None):
    """Keep existing installations aligned with the UCEED-only 2027 syllabus and mock format."""
    if conn is None:
        with get_db() as database:
            ensure_uceed_content(database)
        return

    exam = conn.execute("SELECT id FROM examinations WHERE code = 'UCEED';").fetchone()
    if not exam:
        return
    exam_id = exam["id"]
    conn.execute("UPDATE examinations SET is_active = CASE WHEN code = 'UCEED' THEN 1 ELSE 0 END;")
    conn.execute(
        """
        UPDATE mock_tests SET is_published = 0
        WHERE exam_id IN (SELECT id FROM examinations WHERE code != 'UCEED');
        """
    )

    for index, (subject_id, name, slug) in enumerate(SUBJECTS, 1):
        conn.execute(
            """
            INSERT INTO subjects (id, exam_id, name, slug, order_index)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                exam_id=excluded.exam_id, name=excluded.name, slug=excluded.slug,
                order_index=excluded.order_index;
            """,
            (subject_id, exam_id, name, slug, index),
        )

    for index, (topic_id, subject_id, title, slug, summary, lesson, order_index, difficulty, minutes) in enumerate(TOPICS):
        conn.execute(
            """
            INSERT INTO topics
                (id, subject_id, title, slug, summary, content_markdown, order_index, difficulty,
                 estimated_study_minutes, is_published)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
            ON CONFLICT(id) DO UPDATE SET
                subject_id=excluded.subject_id, title=excluded.title, slug=excluded.slug,
                summary=excluded.summary, content_markdown=excluded.content_markdown,
                order_index=excluded.order_index, difficulty=excluded.difficulty,
                estimated_study_minutes=excluded.estimated_study_minutes, is_published=1;
            """,
            (
                topic_id, subject_id, title, slug, summary,
                _lesson_with_resources(slug, lesson), order_index, difficulty, minutes,
            ),
        )

    pattern = conn.execute(
        "SELECT id FROM examination_patterns WHERE exam_id = ? ORDER BY is_default DESC LIMIT 1;",
        (exam_id,),
    ).fetchone()
    pattern_id = pattern["id"] if pattern else "pat_uceed_2027"
    if not pattern:
        conn.execute(
            """
            INSERT INTO examination_patterns
                (id, exam_id, pattern_name, total_duration_minutes, total_marks, section_rules, is_default)
            VALUES (?, ?, 'UCEED 2027 Official Pattern', 180, 300, '{}', 1);
            """,
            (pattern_id, exam_id),
        )
    pattern_rules = {
        "version": "2027",
        "part_a": {
            "duration_minutes": 120,
            "total_marks": 200,
            "sections": [
                {"type": "NAT", "count": 14, "positive": 4, "negative": 0},
                {"type": "MSQ", "count": 15, "positive": 4, "negative": -1, "partial_marking": True},
                {"type": "MCQ", "count": 28, "positive": 3, "negative": -0.71},
            ],
        },
        "part_b": {
            "duration_minutes": 60,
            "total_marks": 100,
            "sections": [
                {"type": "SUBJECTIVE", "name": "Sketching", "count": 1, "marks": 50},
                {"type": "SUBJECTIVE", "name": "Design Aptitude", "count": 1, "marks": 50},
            ],
        },
    }
    conn.execute(
        """
        UPDATE examination_patterns
        SET pattern_name = 'UCEED 2027 Official Pattern', total_duration_minutes = 180,
            total_marks = 300, section_rules = ?, is_default = 1
        WHERE id = ?;
        """,
        (json.dumps(pattern_rules), pattern_id),
    )

    _ensure_question(
        conn, "q_nat_cube", "top_ortho", "NAT",
        "A solid cube is cut into 6 equal units along each edge after its outside is painted. How many unit cubes have exactly two painted faces?",
        "48", "Only edge cubes excluding corners have two painted faces: 12 × (6 - 2) = 48.", 4, 0,
    )
    _ensure_question(
        conn, "q_msq_ortho", "topic_colour_perception", "MSQ",
        "Which statements about colour perception and colour models are true?",
        None, "RGB is additive light, CMYK is subtractive print, and colour dimensions describe different properties.", 4, -1,
        [("A", "RGB is an additive colour model used for emitted light.", True),
         ("B", "CMYK is commonly used for process printing.", True),
         ("C", "Value describes lightness or darkness.", True),
         ("D", "CMYK is the additive model used by phone screens.", False)],
    )
    _ensure_question(
        conn, "q_mcq_color", "top_gear", "MCQ",
        "A 20-tooth gear drives a 60-tooth external gear. If the first turns clockwise at 180 rpm, how does the second turn?",
        None, "The driven gear rotates oppositely and at 180 × 20/60 = 60 rpm.", 3, 0.71,
        [("A", "60 rpm counter-clockwise", True), ("B", "60 rpm clockwise", False),
         ("C", "540 rpm counter-clockwise", False), ("D", "540 rpm clockwise", False)],
    )
    _ensure_question(
        conn, "q_subj_perspective", "top_persp", "SUBJECTIVE",
        "Sketch a familiar indoor scene from a clear viewpoint. Show believable perspective, a person interacting with an object, and a consistent light source.",
        None, "Self-review: perspective and viewpoint (15), composition and depth (15), proportion and gesture (10), line quality and light (10). This is a practice rubric, not official examiner scoring.", 50, 0,
    )

    for index, (topic_id, statement, answer, explanation) in enumerate(NAT_QUESTIONS, 1):
        _ensure_question(conn, f"uceed_nat_{index:02}", topic_id, "NAT", statement, answer, explanation, 4, 0)

    for index, (topic_id, statement, option_texts, correct, explanation) in enumerate(MSQ_QUESTIONS, 1):
        options = [(chr(65 + i), text, chr(65 + i) in correct) for i, text in enumerate(option_texts)]
        _ensure_question(conn, f"uceed_msq_{index:02}", topic_id, "MSQ", statement, None, explanation, 4, -1, options)

    for index, (topic_id, statement, option_texts, correct, explanation) in enumerate(MCQ_QUESTIONS, 1):
        options = [(chr(65 + i), text, chr(65 + i) == correct) for i, text in enumerate(option_texts)]
        _ensure_question(conn, f"uceed_mcq_{index:02}", topic_id, "MCQ", statement, None, explanation, 3, 0.71, options)

    for index, (topic_id, statement, answer, explanation) in enumerate(NAT_QUESTIONS_PAPER_2, 1):
        _ensure_question(conn, f"uceed_p2_nat_{index:02}", topic_id, "NAT", statement, answer, explanation, 4, 0)

    for index, (topic_id, statement, option_texts, correct, explanation) in enumerate(MSQ_QUESTIONS_PAPER_2, 1):
        options = [(chr(65 + i), text, chr(65 + i) in correct) for i, text in enumerate(option_texts)]
        _ensure_question(conn, f"uceed_p2_msq_{index:02}", topic_id, "MSQ", statement, None, explanation, 4, -1, options)

    for index, (topic_id, statement, option_texts, correct, explanation) in enumerate(MCQ_QUESTIONS_PAPER_2, 1):
        correct_text = option_texts[ord(correct) - ord("A")]
        shift = (index - 1) % len(option_texts)
        rotated_options = option_texts[shift:] + option_texts[:shift]
        options = [
            (chr(65 + i), text, text == correct_text)
            for i, text in enumerate(rotated_options)
        ]
        _ensure_question(conn, f"uceed_p2_mcq_{index:02}", topic_id, "MCQ", statement, None, explanation, 3, 0.71, options)

    _ensure_question(
        conn, "uceed_part_b_design", "topic_design_solution", "SUBJECTIVE",
        "Design a practical way to help a first-time visitor find a room in a busy public building. Sketch the key interaction in context and annotate how it supports different users.",
        None, "Self-review: user need and context (15), clarity and usability (15), inclusion and accessibility (10), communication and feasibility (10). This is a practice rubric, not official examiner scoring.", 50, 0,
    )

    _ensure_question(
        conn, "uceed_p2_part_b_sketch", "topic_composition", "SUBJECTIVE",
        "Draw a small public waiting area from an elevated viewpoint. Include at least three people using the space in different ways, show clear foreground and background, and use light and shadow to explain the forms.",
        None, "Self-review: viewpoint and spatial depth (15), composition (15), proportion and activity (10), tonal clarity (10). This is original practice material, not official examiner scoring.", 50, 0,
    )
    _ensure_question(
        conn, "uceed_p2_part_b_design", "topic_design_problem", "SUBJECTIVE",
        "Design a reusable way for a neighbourhood market shopper to carry fragile purchases by bicycle. Sketch the solution in use and annotate how it attaches, protects items and can be adapted for different loads.",
        None, "Self-review: understanding of user and context (15), safety and usability (15), adaptability (10), clarity and feasibility (10). This is original practice material, not official examiner scoring.", 50, 0,
    )

    conn.execute("UPDATE questions SET correct_answer = '48' WHERE id = 'q_nat_cube';")
    conn.execute("UPDATE documents SET exam_code = 'UCEED' WHERE id = 'doc_design_principles';")
    chunks = conn.execute(
        "SELECT id, metadata_json FROM document_chunks WHERE document_id = 'doc_design_principles';"
    ).fetchall()
    for chunk in chunks:
        metadata = json.loads(chunk["metadata_json"]) if chunk["metadata_json"] else {}
        if metadata.get("exam") != "UCEED":
            metadata["exam"] = "UCEED"
            conn.execute(
                "UPDATE document_chunks SET metadata_json = ? WHERE id = ?;",
                (json.dumps(metadata), chunk["id"]),
            )
    conn.execute(
        """
        DELETE FROM videos
        WHERE youtube_video_id IN ('Gk3bL-y4PqI', 'Qj1FK8n7WgY', 'YQfsnU_D95g');
        """
    )

    first_test = conn.execute(
        "SELECT id FROM mock_tests WHERE id = 'mock_uceed_all_india_1';"
    ).fetchone()
    first_test_id = first_test["id"] if first_test else "mock_uceed_full_length_2027"
    _ensure_mock_test(
        conn,
        exam_id,
        pattern_id,
        first_test_id,
        1,
        {
            "NAT": ["q_nat_cube"] + [f"uceed_nat_{index:02}" for index in range(1, 14)],
            "MSQ": ["q_msq_ortho"] + [f"uceed_msq_{index:02}" for index in range(1, 15)],
            "MCQ": ["q_mcq_color"] + [f"uceed_mcq_{index:02}" for index in range(1, 28)],
            "SUBJECTIVE": ["q_subj_perspective", "uceed_part_b_design"],
        },
    )
    _ensure_mock_test(
        conn,
        exam_id,
        pattern_id,
        "mock_uceed_full_length_2027_02",
        2,
        {
            "NAT": [f"uceed_p2_nat_{index:02}" for index in range(1, 15)],
            "MSQ": [f"uceed_p2_msq_{index:02}" for index in range(1, 16)],
            "MCQ": [f"uceed_p2_mcq_{index:02}" for index in range(1, 29)],
            "SUBJECTIVE": ["uceed_p2_part_b_sketch", "uceed_p2_part_b_design"],
        },
    )
