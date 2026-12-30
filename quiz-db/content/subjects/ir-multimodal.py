from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ir-multimodal"

TOPICS = [
    ("no-words", "Searching things that have no words"),
    ("low-level", "Colour, texture and local features"),
    ("visual-words", "Bag of visual words"),
    ("image-embeddings", "Learned image embeddings and similarity"),
    ("shared-space", "Shared text-image spaces"),
    ("contrastive", "Contrastive training of a text-image space"),
    ("audio", "Audio search: spectrograms, fingerprints, transcripts"),
    ("video", "Video search: shots, keyframes and moments"),
    ("fusion", "Combining several signals"),
    ("eval-risks", "Evaluation and failure modes"),
]

LESSONS = {
    "no-words": lesson(
        "A text search engine matches words. A photo, a song or a video has none, so before you can search it "
        "you must decide what will stand in for the words, and know what that stand-in leaves out.",
        ["An image file stores colour values for pixels. Nothing in it says 'elephant', so a word index needs "
         "text from elsewhere: a caption, tags, the file name or the words near it on a page.",
         "Text written by people usually names what they noticed, but it is slow to make, often missing, and "
         "two people use different words for one thing.",
         "Query by example avoids words: the query is itself a picture or a sound, and the system returns the "
         "stored items most similar to it.",
         "Similar numbers are not similar meaning. The distance between what a program computes from pixels and "
         "what a person sees is called the semantic gap."],
        example="""
What each stand-in knows about one holiday photo
  file name     DSC_0098.jpg            nothing useful
  tags          family, train           what someone typed
  page text     "Our trip to Ooty"      where, perhaps
  pixels        greens, one dark band   colours, no names
  the person    toy train in the hills  the meaning
""",
        lang="text",
        trap="Assuming the search engine 'sees' the photo. If it matches only words, a perfect picture with no "
             "text is invisible, and a wrong caption is believed."),
    "low-level": lesson(
        "The first image search systems compared simple measurements: which colours, how rough, which corners. "
        "They are still quick and useful, once you know what each one ignores.",
        ["A colour histogram divides colours into ranges (bins) and counts the pixels in each. Divided by the "
         "number of pixels, it gives shares that do not depend on image size.",
         "Histogram intersection compares two histograms: take the smaller share in each bin and add them up. "
         "The result is 1 for identical histograms.",
         "A histogram forgets where the colours were and what they belong to, so very different scenes can have "
         "equal histograms.",
         "Texture describes how values change between neighbouring pixels: smooth, striped, grainy.",
         "A keypoint is a distinctive spot, such as a corner, that can be found again in another photo. The "
         "patch around it is stored as a short vector, its descriptor."],
        example="""
import numpy as np
beach = np.array([0.6, 0.1, 0.3])   # blue, green, sand
field = np.array([0.4, 0.6, 0.0])
smaller = np.minimum(beach, field)
print(smaller)                      # [0.4 0.1 0. ]
print(round(float(smaller.sum()), 2))   # 0.5
""",
        trap="Reading a high colour match as 'same thing'. A histogram matches a tomato with a red bus if the "
             "shares of red are alike. It answers 'same colours?', not 'same object?'."),
    "visual-words": lesson(
        "Text search is fast because documents share words. A bag of visual words gives images something like "
        "words, so the same index and the same weighting can be used for pictures.",
        ["Collect descriptors (vectors for small patches) from many images and cluster them. Each cluster centre "
         "is one visual word, and all centres together are the vocabulary.",
         "To index an image, replace each of its patches by the nearest centre and count how often each centre "
         "was used. That count vector is the bag.",
         "An inverted index can then list, for each visual word, the images that contain it, so a query touches "
         "only images that share a word with it.",
         "Patches found in almost every image say little; rare ones say a lot. The weighting used for rare words "
         "in text works here too.",
         "The bag forgets where each patch was, just as a bag of words forgets word order."],
        example="""
import numpy as np
centres = np.array([0.0, 5.0, 20.0])     # 3 visual words
patches = np.array([19.0, 4.0, 6.5, 1.0, 5.5, 23.0])
gaps = np.abs(patches[:, None] - centres)
words = gaps.argmin(axis=1)
print(words)                             # [2 1 1 0 1 2]
print(np.bincount(words))                # [1 3 2]
""",
        trap="Thinking a visual word has a name such as 'wheel'. It is only a typical patch; no person chose it, "
             "and one object is usually spread over many visual words."),
    "image-embeddings": lesson(
        "A neural network can turn a whole picture into one list of numbers that says more about its content "
        "than colours do. Search then becomes: find the closest lists.",
        ["An image embedding is a vector made by a trained network. Images that the training treated as alike "
         "get vectors that lie close together.",
         "Encode every stored image once, keep the vectors, encode the query with the same network, and return "
         "the images whose vectors are nearest.",
         "What counts as similar was fixed by the training. A network trained to name objects may ignore colour "
         "or brand, because it never needed them.",
         "Some vector is always the nearest, even if nothing in the collection fits. Look at the score too, not "
         "only at the order.",
         "One vector sums up the whole picture, so a small object in a corner has little influence. Vectors for "
         "separate regions keep it, at the price of a larger index."],
        example="""
import numpy as np
stored = np.array([[0.2, 0.9],     # 0: steel tiffin box
                   [0.8, 0.5],     # 1: clay pot
                   [0.9, 0.2]])    # 2: clay lamp
query = np.array([1.0, 0.1])       # photo of a clay lamp
scores = stored @ query
print(scores.round(2))             # [0.29 0.85 0.92]
print(scores.argmax())             # 2
""",
        trap="Expecting the model to know which likeness you mean. 'Same product', 'same colour' and 'same kind "
             "of thing' are different questions, and one embedding answers the one it was trained for."),
    "shared-space": lesson(
        "If sentences and pictures are placed in the same space, a typed sentence can find a photo that nobody "
        "ever described. This one idea gives text-to-image search and labelling without a trained classifier.",
        ["Two encoders are trained to agree: one turns an image into a vector, the other turns text into a "
         "vector of the same length. A matching image and text end up close.",
         "To search, encode only the sentence and compare it with the image vectors that are already stored. No "
         "caption is needed.",
         "Zero-shot labelling: write each possible label as a short text, encode the texts, and give the image "
         "the label whose vector is closest. No training on those labels is needed.",
         "The wording of a label matters, because the text encoder sees nothing else. 'A photo of a bat, the "
         "animal' is clearer than 'bat'.",
         "One vector per item is a summary. It tends to record what is present better than counts, positions, "
         "relations or the word 'no'."],
        example="""
import numpy as np
image = np.array([0.8, 0.6])
labels = {"a photo of a mosque": [0.0, 1.0],
          "a photo of a boat": [1.0, 0.0]}
for text, v in labels.items():
    print(text, round(float(image @ np.array(v)), 1))
# a photo of a mosque 0.6
# a photo of a boat 0.8     <- the label chosen
""",
        trap="Taking the best label as true. The method picks the closest of the labels you offered; a photo of "
             "a lizard offered only 'mosque' and 'boat' still gets one of them."),
    "contrastive": lesson(
        "How do two separate encoders learn to agree? By a matching game: given a handful of pictures and a "
        "handful of captions, work out which belongs to which.",
        ["The training data is pairs: an image and a text that goes with it. Captions found on web pages are "
         "often used, so nobody has to label classes.",
         "A batch of n pairs gives an n x n table of similarities, images as rows and texts as columns. Cell "
         "(i, i) holds a true pair; every other cell is a mismatch.",
         "Training pushes the true pairs up and the mismatches down, both along each row (image finds its text) "
         "and along each column (text finds its image).",
         "The mismatches come free from the other pairs in the batch. Easy ones teach little; pictures that look "
         "alike but have different captions teach fine detail.",
         "The order of images and texts must stay in step. If one side is shuffled, wrong pairs are taught as "
         "true ones."],
        example="""
            "an elephant"  "a kite"  "a plate of idli"
photo 1          0.8          0.1          0.0
photo 2          0.2          0.7          0.1
photo 3          0.1          0.0          0.9

true pairs (diagonal): 0.8, 0.7, 0.9   -> push up
the other 6 cells                      -> push down
""",
        lang="text",
        trap="Taking every other cell of the table for a true mismatch. If two photos in a batch both show a kite, "
             "each caption fits both, yet the training pushes two fitting pairs of photo and caption apart."),
    "audio": lesson(
        "'Which song is this?', 'find a sound like this' and 'who mentioned the refund?' are three different "
        "searches over sound. Each needs its own kind of feature.",
        ["A waveform is a list of air-pressure samples, thousands per second. A spectrogram cuts it into short "
         "windows and shows how strong each frequency (pitch) is in each window.",
         "A fingerprint is a set of small codes, often made from the strongest peaks of the spectrogram. It "
         "recognises one exact recording, even from a short noisy clip.",
         "An audio embedding places clips that sound alike near each other. It finds similar sounds but does not "
         "prove that two clips are the same recording.",
         "Speech is usually searched through a transcript made by a speech recogniser. A word that was "
         "recognised wrongly cannot be found by typing it.",
         "Names and rare terms tend to be misheard more often than common words, and they are often what people "
         "search for."],
        example="""
Which feature answers which question?
  "Which recording is playing here?"  -> fingerprint
  "More tracks that sound like this"  -> audio embedding
  "Who said 'late delivery'?"         -> transcript

seconds x samples per second = samples
5 x 8,000 = 40,000;  in windows of 1,000 -> 40 windows
""",
        lang="text",
        trap="Reading a transcript as what was said. It is the recogniser's best guess, and an empty result may "
             "mean 'written down differently', not 'never mentioned'."),
    "video": lesson(
        "One hour of video is about a hundred thousand pictures plus a sound track. Good video search is mostly "
        "about deciding what not to index, and still opening the video at the right second.",
        ["Frames = seconds x frames per second. Neighbouring frames are nearly equal, so indexing all of them "
         "pays many times for the same picture.",
         "A shot is a run of frames filmed without a cut. A keyframe is one frame chosen to stand for a shot or "
         "for a fixed stretch of time.",
         "A simple cut detector compares each frame with the one before and reports a cut where the change is "
         "larger than a threshold.",
         "People look for a moment, not a file. Store the time with each indexed frame or sentence, and join "
         "neighbouring hits into one time span.",
         "A still frame shows things and places, not movement or order. Actions need several frames, and speech "
         "needs the transcript."],
        example="""
import numpy as np
# average brightness of 6 frames in a row
b = np.array([80, 82, 81, 15, 16, 14])
change = np.abs(np.diff(b))
print(change)                       # [ 2  1 66  1  2]
print(np.where(change > 30)[0] + 1)     # [3]
# frame 3 (counting from 0) starts a new shot
""",
        trap="Returning only the name of the video. A user who gets a two-hour file for a ten-second answer has to "
             "search again by hand. Without stored times, the index cannot say where the match is."),
    "fusion": lesson(
        "A video has pictures, speech and a title; a product has a photo and a description. Each signal is wrong "
        "at times. Fusion combines them so that one can cover for another.",
        ["Late fusion: each signal is scored on its own, then the scores are combined, for example as a weighted "
         "average. It is simple, and each part can be tested alone.",
         "Early fusion: the features of all signals go together into one model. It can learn how the signals "
         "relate, but it needs training data that has all of them.",
         "Scores must be on comparable scales before they are added. Otherwise the signal with the largest "
         "numbers decides almost alone.",
         "A signal can be missing: a silent clip, a photo without a caption. Missing means unknown, so combine "
         "the signals that exist instead of counting a zero."],
        example="""
def fuse(scores, weights):
    have = [k for k in scores if scores[k] is not None]
    total = sum(weights[k] for k in have)
    return sum(weights[k] * scores[k] for k in have) / total

w = {"image": 3, "title": 1}
print(fuse({"image": 0.5, "title": 0.1}, w))    # 0.4
print(fuse({"image": 0.5, "title": None}, w))   # 0.5
""",
        trap="Adding a word-match score of 18 to an image similarity of 0.7. The sum looks like teamwork, but "
             "the image moves the total by less than 1, so it matters only where the word scores are nearly tied."),
    "eval-risks": lesson(
        "A demo with ten nice pictures proves little. This topic covers how image, audio and video search fails "
        "for real users, and what to check before you trust it.",
        ["Copies of one picture (resized, recompressed, lightly cropped) can fill the first page. Group them and "
         "show one, or a list of 'good' results offers a single choice.",
         "A perceptual hash is a short code that stays the same, or nearly so, when a picture is resized or "
         "brightened a little. Equal or close codes point to copies.",
         "Captions carry the habits and prejudices of the people who wrote them, and a model trained on them can "
         "repeat these in its results.",
         "A model trained on pictures with captions can be misled by words that are visible in a picture, put there "
         "by accident or on purpose.",
         "Faces and voices identify people. Report quality per group of users, and ask whether a person search "
         "should exist at all before you tune it."],
        example="""
import numpy as np
def code(img):                  # 1 where above average
    return (img > img.mean()).astype(int).ravel()

photo = np.array([[90, 10], [20, 80]])
other = np.array([[10, 90], [15, 85]])
print(code(photo))              # [1 0 0 1]
print(code(photo // 2))         # [1 0 0 1]  darker copy
print(code(other))              # [0 1 0 1]
""",
        trap="Reporting one average. A voice search that works for 95% of all queries can still fail most of the "
             "time for one accent, if that accent is a small part of the test set."),
}

QUESTIONS = [
    # ---------------------------------------------------------------- no-words
    mcq("Some image search systems offer 'query by example'. What does the user do, and what comes back?",
        ["Gives an image and gets similar images",
         "Types a caption and gets matching images",
         "Picks a tag from a list and gets its images",
         "Gives an image and gets its file name"], 0,
        "The example takes the place of the typed words.",
        "In query by example the query is itself an image (or a sound), and the system ranks stored items by how "
        "similar they are to it. Typing a caption or picking a tag is still searching by words.",
        analogy="Showing the shopkeeper a button and asking for 'more like this one' when you do not know what "
                "the button is called.",
        topic="no-words", level=1),
    tf("A photo is saved as IMG_2041.jpg with no caption, tags or nearby text. A search engine that matches only "
       "words cannot find it by what it shows.", True,
       "Which words has the engine been given for this photo?",
       "The file holds colour values, not words. The only text is 'IMG_2041', so a query such as 'camel at "
       "sunset' has nothing to match, however clear the picture is.",
       topic="no-words", level=1),
    out("photos = {\n"
        "    'p1': {'dog', 'beach'},\n"
        "    'p2': {'puppy', 'sand'},\n"
        "    'p3': {'dog', 'park'},\n"
        "}\n"
        "print([p for p, tags in photos.items() if 'dog' in tags])",
        ["['p1', 'p3']", "['p1', 'p2', 'p3']", "['p1']", "['p2']"], 0,
        "The test looks for the exact tag, not for its meaning.",
        "Only p1 and p3 carry the tag 'dog'. Photo p2 shows a dog as well, but its owner typed 'puppy', and a "
        "word match knows nothing about words that mean almost the same.",
        question="Each photo has a set of hand-written tags. What does this print?",
        topic="no-words", level=1),
    mcq("In image search, what does the term 'semantic gap' describe?",
        ["The distance between pixel measurements and what a person sees in the picture",
         "The difference between a picture's size in the file and its size on the screen",
         "The delay between adding a picture and being able to find it in the index",
         "The difference in wording between a query and the caption of the picture"], 0,
        "'Semantic' is about meaning. Meaning compared with what?",
        "A program computes colours, edges and other numbers; a person sees 'a wedding'. The same measurements can "
        "come from scenes with different meanings, and one meaning can look many ways. Different wording for one "
        "idea is a separate problem, which text search has too.",
        diagram="""
 pixels -> colours, edges -> shapes ->  ???  -> "a wedding"
 |______ easy to compute _________|    gap      meaning
""",
        topic="no-words", level=2),
    out("import numpy as np\n"
        "a = np.array([[0, 9, 0, 9],\n"
        "              [0, 9, 0, 9]])       # stripes\n"
        "b = np.roll(a, 1, axis=1)          # same stripes, moved 1 pixel\n"
        "c = np.full((2, 4), 5)             # plain grey\n"
        "print(np.abs(a - b).sum(), np.abs(a - c).sum())",
        ["72 36", "0 36", "36 72", "18 36"], 0,
        "After the move, every 0 lies on a 9. Then compare each stripe with 5.",
        "All 8 pixels differ by 9 between a and b: 72. Against plain grey, four pixels differ by 5 and four by 4: "
        "36. Measured pixel by pixel, the plain grey image is 'closer' to the stripes than the same stripes moved "
        "by one pixel. This is why raw pixels make a poor search feature.",
        question="Two images are compared by adding up the differences of their pixels, so a smaller sum means "
                 "'more alike'. What does this print?",
        topic="no-words", level=2),
    mcq("A web image search indexes each picture under the words of the page around it. A page about the Taj "
        "Mahal also has a photo of a tour bus with no caption. What is the likely result?",
        ["The bus photo can come up for the query 'Taj Mahal'",
         "The bus photo can come up only for the query 'bus'",
         "The page is left out, since text and photo disagree",
         "The bus photo is indexed under its main colours"], 0,
        "Which words does the system have for this picture?",
        "The engine uses nearby words as a stand-in for the content. The nearby words are about the Taj Mahal, so "
        "the bus is filed there. Nothing in this system looks at the pixels, so it cannot notice the "
        "disagreement.",
        topic="no-words", level=2),
    fill("Writing tags for one photo takes a person 20 seconds. In 6 hours of work, one person tags _____ photos "
         "(write a whole number, digits only).", "1080",
         "First find how many photos fit into one hour.",
         "3,600 / 20 = 180 photos per hour, and 6 x 180 = 1,080. At that speed, a million photos would take one "
         "person more than 900 such days. This is why large collections need automatic descriptions or embeddings.",
         topic="no-words", level=2),
    mcq("Two agencies tag photos for one archive. One writes 'auto-rickshaw', the other writes 'tuk-tuk'. A "
        "search for either word finds only half of the photos. Which step attacks the cause?",
        ["Map the tags of both agencies to one agreed list of terms",
         "Ask both agencies to add a larger number of tags to each photo",
         "Show more results on each page for every search by tag",
         "Rank photos with many tags above photos with only one"], 0,
        "The photos are tagged and the tags are right. So what differs?",
        "Both tags are correct, but they are two names for one thing. An agreed list (or a synonym table used at "
        "search time) joins them. More results or a new order cannot bring back photos that never matched, and "
        "extra tags help only if someone happens to write the other name.",
        topic="no-words", level=3),
    mcq("A model writes one sentence for each photo, and only these sentences are indexed. A search for 'umbrella' "
        "misses photos with an umbrella in the background, although the same model says 'yes' when it is asked "
        "about an umbrella in them. Why?",
        ["A sentence is a summary, and what it leaves out is never indexed",
         "A word index can match only the first word of each description",
         "The model must see the query before it can write any sentence",
         "A sentence that was not written by a person cannot be indexed"], 0,
        "The model can recognise the umbrella. Follow what reaches the index.",
        "The choice of what to mention is made at indexing time, before any query is known. A short description "
        "covers the main subject and drops the background. Longer descriptions, a list of detected objects, or "
        "an image embedding stored next to the text all keep more of the picture.",
        diagram="""
 photo: girl, bicycle, wall, umbrella, dog
   |  one sentence
   v
 "A girl rides a bicycle."   -> index: girl, rides, bicycle
 umbrella, dog, wall         -> lost before any query
""",
        topic="no-words", level=4),
    # ---------------------------------------------------------------- low-level
    mcq("What does a colour histogram of an image store?",
        ["How many pixels fall into each range of colours",
         "Which colour is found at each pixel position",
         "The single average colour of all the pixels",
         "Where one area of colour meets the next one"], 0,
        "A histogram is a set of counts.",
        "Colours are divided into ranges called bins, and the histogram counts the pixels in each bin. Storing a "
        "colour for each position would be the image itself; one average throws away even the mix of colours.",
        analogy="Sorting a bag of mixed lentils into jars by colour and writing down how many went into each jar.",
        topic="low-level", level=1),
    out("import numpy as np\n"
        "# each pixel is a colour number: 0 = red, 1 = green, 2 = blue\n"
        "img = np.array([[0, 0, 2],\n"
        "                [1, 2, 2]])\n"
        "print(np.bincount(img.ravel()).tolist())",
        ["[2, 1, 3]", "[3, 3]", "[0, 1, 2]", "[1, 2, 3]"], 0,
        "Count the red pixels first, then the green ones, then the blue ones.",
        "There are 2 red pixels, 1 green and 3 blue, listed in the order of the colour numbers. `bincount` counts "
        "how often each whole number occurs, which is exactly a histogram.",
        question="`np.bincount` counts how often 0, 1, 2, ... occur. What does this print?",
        topic="low-level", level=1),
    tf("If two images have exactly the same colour histogram, they show the same picture.", False,
       "Cut a photo into small squares and shuffle them. Which counts change?",
       "Shuffling the pixels changes the picture completely but not a single count. A histogram records how much "
       "of each colour there is, not where it is or what it belongs to.",
       diagram="""
 R R B B       R B R B
 R R B B       B R B R
 two blocks    a chessboard      both: 4 red, 4 blue
""",
       topic="low-level", level=1),
    fill("A colour is made of red, green and blue. Each of the three is divided into 4 ranges, and every "
         "combination of ranges is one bin. The histogram has _____ bins (a whole number).", "64",
         "Every range of red can go with every range of green and of blue.",
         "4 x 4 x 4 = 64. Adding (4 + 4 + 4 = 12) would describe three separate histograms, one per channel. More "
         "ranges tell colours apart better but leave few pixels in each bin.",
         topic="low-level", level=2),
    out("import numpy as np\n"
        "a = np.array([0.5, 0.3, 0.2])     # share of red, green, blue\n"
        "b = np.array([0.1, 0.3, 0.6])\n"
        "print(round(float(np.minimum(a, b).sum()), 2))",
        ["0.6", "0.8", "1.4", "1.0"], 0,
        "Take the smaller share for each colour, then add the three.",
        "The smaller shares are 0.1, 0.3 and 0.2, which add up to 0.6. This is histogram intersection: the part of "
        "the two images' colours that overlaps. 0.8 is the sum of the differences and 1.4 the sum of the larger "
        "shares.",
        question="Two images are compared by the overlap of their colour histograms. What does this print?",
        topic="low-level", level=2),
    mcq("What makes a spot in a photo a good 'keypoint' for matching it with another photo of the same scene?",
        ["It is distinctive, so it can be found again from a new position",
         "It is exactly at the centre, so the two photos can be lined up",
         "It is the brightest pixel, so noise in the photo cannot hide it",
         "It is plain, so it looks the same as the spots all around it"], 0,
        "You must be able to point to the same spot in both photos.",
        "Corners and other distinctive patches can be detected again after the camera has moved. The centre of the "
        "photo is a different part of the scene in each picture, and a plain patch of wall could be anywhere.",
        analogy="Meeting a friend 'at the clock tower' works; 'at the grey wall' does not.",
        topic="low-level", level=2),
    out("import numpy as np\n"
        "cloth = np.array([0, 9, 0, 9, 0, 9])     # fine stripes\n"
        "flag = np.array([0, 0, 0, 9, 9, 9])      # two plain halves\n"
        "print(np.abs(np.diff(cloth)).sum(), np.abs(np.diff(flag)).sum())",
        ["45 9", "27 27", "9 45", "54 18"], 0,
        "`np.diff` gives the change from each pixel to the next. Count the jumps in each row.",
        "The stripes jump by 9 at each of the 5 steps: 45. The two halves have a single jump: 9. Both rows have "
        "three 0s and three 9s, so their histograms are equal; the amount of change between neighbours, which is "
        "a simple texture measure, tells them apart.",
        question="Each row of pixels has the same grey levels in a different arrangement. What does this print?",
        topic="low-level", level=2),
    mcq("Flag A has three equal stripes: orange, white, green from top to bottom. Flag B has the same stripes with "
        "green on top. A colour histogram cannot tell them apart. Which change fixes that?",
        ["Compute one histogram for each horizontal band",
         "Compute one histogram with twice as many bins",
         "Divide every histogram by the number of pixels",
         "Give the bins for orange and green more weight"], 0,
        "The amounts of colour are equal. What is different?",
        "Only the position differs, so position has to enter the feature: with one histogram per band, the top "
        "bands disagree. Finer bins, scaling and weights still work on the same totals, which are equal for both "
        "flags.",
        diagram="""
 A: orange     B: green      whole image: equal counts
    white         white      top band:    orange vs green
    green         orange     bottom band: green vs orange
""",
        topic="low-level", level=3),
    out("import numpy as np\n"
        "a = np.array([63, 63, 63, 63])     # grey levels, 0-255\n"
        "b = a + 1                          # a very slightly lighter copy\n"
        "ha = np.bincount(a // 64, minlength=4)\n"
        "hb = np.bincount(b // 64, minlength=4)\n"
        "print(np.minimum(ha, hb).sum())",
        ["0", "4", "3", "1"], 0,
        "Each bin is 64 levels wide. Work out 63 // 64 and 64 // 64.",
        "63 // 64 is 0 and 64 // 64 is 1, so all of a is in bin 0 and all of b in bin 1. The overlap is 0, although "
        "no eye could see the difference. Hard bin edges cause this; sharing each pixel between neighbouring bins "
        "softens it.",
        question="Two almost equal images are put into 4 grey bins, and the overlap is counted in pixels. What "
                 "does this print?",
        topic="low-level", level=3),
    mcq("A photo search accepts a stored picture only if its matched keypoints all moved by nearly the same shift. It "
        "rejects the stored picture below, although that picture shows the same poster as the query. What is the best "
        "explanation?",
        ["The poster is twice as large there, so each point shifts differently",
         "The poster is turned by a quarter there, so its points change sides",
         "The poster is mirrored there, so its points swap left and right",
         "The four matches are chance hits, since no two shifts are equal"], 0,
        "Compare the distance between two points of the query with the distance between their matches.",
        "Points 4 apart in the query are 8 apart in the stored picture, and 3 becomes 6: every match fits 'double it, "
        "then move by (10, 2)'. Chance hits would not fit one rule. Checking that matches agree on one movement removes "
        "many false matches, but the movement must allow for a change of size (and usually of angle).",
        code="""
query (x, y)    best match    shift
  (0, 0)         (10, 2)      (10, 2)
  (4, 0)         (18, 2)      (14, 2)
  (0, 3)         (10, 8)      (10, 5)
  (5, 5)         (20, 12)     (15, 7)
""",
        lang="text",
        diagram="""
 query     doubled     moved by (10, 2)
 (0, 0)    (0, 0)      (10, 2)
 (4, 0)    (8, 0)      (18, 2)
 (0, 3)    (0, 6)      (10, 8)
 (5, 5)    (10, 10)    (20, 12)    all four fit
""",
        topic="low-level", level=4),
    # ---------------------------------------------------------------- visual-words
    mcq("A 'bag of visual words' describes an image by counting visual words. What is a visual word?",
        ["A typical small patch that stands for all patches like it",
         "A word from the caption that names a thing in the picture",
         "A piece of writing that can be read inside of the picture",
         "A label such as 'dog' that is given to the whole picture"], 0,
        "It plays the part of a word, but it is made from the image itself.",
        "Many small patches are grouped by likeness, and each group's typical member is one visual word. It is not "
        "language: a visual word may be 'dark corner on a light background', and nobody ever names it.",
        topic="visual-words", level=1),
    fill("Five patches of an image are replaced by the visual words 2, 0, 2, 1, 2. In the bag for this image, the "
         "count for visual word 2 is _____ (a whole number).", "3",
         "Go through the list and count.",
         "Visual word 2 occurs three times. The whole bag is 1 for word 0, 1 for word 1 and 3 for word 2, just as "
         "a text is reduced to word counts.",
         topic="visual-words", level=1),
    tf("In a plain bag of visual words, moving a patch from the top of the image to the bottom does not change the "
       "description of the image.", True,
       "What does a bag of words remember about word order?",
       "Only the counts are stored. The position of each patch is dropped, in the same way that a bag of words "
       "drops the order of the words in a sentence.",
       analogy="A shopping bag tells you what was bought, not which shelf each thing came from.",
       topic="visual-words", level=1),
    out("import numpy as np\n"
        "centres = np.array([[0, 0], [10, 10]])      # 2 visual words\n"
        "patches = np.array([[1, 0], [9, 9], [0, 2], [2, 1], [8, 10]])\n"
        "d = ((patches[:, None] - centres) ** 2).sum(axis=2)\n"
        "word = d.argmin(axis=1)\n"
        "print(np.bincount(word).tolist())",
        ["[3, 2]", "[2, 3]", "[0, 1, 0, 0, 1]", "[5, 5]"], 0,
        "`d` holds the distance of each patch to each centre. Which centre is each patch near?",
        "Patches (1, 0), (0, 2) and (2, 1) are nearest to the first centre, (9, 9) and (8, 10) to the second, so "
        "the counts are 3 and 2. [0, 1, 0, 0, 1] is `word`, the assignment before counting.",
        diagram="""
 (0,0) *  o o           centre 0 gets 3 patches
          o
                  o o
                  * (10,10)   centre 1 gets 2 patches
""",
        topic="visual-words", level=2),
    mcq("Once every image is a bag of visual words, which tool from text search makes a query fast on a large "
        "collection?",
        ["An index that lists the images for each visual word",
         "A dictionary that gives a caption for each visual word",
         "A scan that compares the pixels of all stored images",
         "A spelling corrector that repairs each visual word"], 0,
        "How does a text engine avoid opening every document?",
        "This is an inverted index: look up only the visual words of the query and visit only the images on those "
        "lists. A scan of all pixels is what the method avoids, and visual words have no captions or spelling.",
        diagram="""
 word 17 -> img 3, img 8, img 91
 word 42 -> img 8, img 20
 query has words 17 and 42  ->  img 8 is on both lists
""",
        topic="visual-words", level=2),
    out("import math\n"
        "found_in = {'sky': 4, 'carving': 1}        # out of 4 images\n"
        "weight = {w: math.log2(4 / n) for w, n in found_in.items()}\n"
        "A = {'sky': 5, 'carving': 0}\n"
        "B = {'sky': 1, 'carving': 1}\n"
        "for img in (A, B):\n"
        "    print(sum(weight[w] * img[w] for w in weight))",
        ["0.0\n2.0", "5.0\n2.0", "10.0\n2.0", "2.0\n0.0"], 0,
        "What is the weight of a visual word that every image contains?",
        "log2(4 / 4) = 0 for the sky patch and log2(4 / 1) = 2 for the carving. A scores 5 x 0 + 0 = 0 and B scores "
        "0 + 2 = 2. A patch that is in every image cannot help to choose between images, however often it occurs.",
        question="Two images are scored for a query that has one sky patch and one carving patch. What does this "
                 "print?",
        topic="visual-words", level=2),
    mcq("An image collection is indexed with a vocabulary of only 20 visual words. What is the most likely problem?",
        ["Unlike patches share a word, so unrelated images match",
         "Like patches get different words, so true matches are lost",
         "Most images contain no visual word, so they cannot be found",
         "The list for each word gets very short, so results run out"], 0,
        "Many thousands of different patches must fit into 20 groups.",
        "With few groups, each one covers patches that look quite different, so nearly every image contains nearly "
        "every word and the lists are long. Splitting like patches into different words is the opposite problem, "
        "which comes with a very large vocabulary.",
        topic="visual-words", level=3),
    out("import numpy as np\n"
        "centres = np.array([0.0, 10.0])      # 2 visual words\n"
        "words = [int(np.abs(centres - x).argmin()) for x in (4.9, 5.1, 9.8)]\n"
        "print(words)",
        ["[0, 1, 1]", "[0, 0, 1]", "[1, 1, 1]", "[0, 1, 2]"], 0,
        "The border between the two words lies half-way between the centres.",
        "The border is at 5. The patch at 4.9 goes to word 0 and the patch at 5.1 to word 1, so two almost equal "
        "patches do not match, while 5.1 and 9.8 count as the same. Giving each patch to several near centres "
        "with weights (soft assignment) reduces the effect.",
        question="Three patches, each described by one number, are given to the nearest visual word. What does this "
                 "print?",
        diagram="""
 word 0                border               word 1
   0 ------------- 4.9 | 5.1 ---------- 9.8 - 10
                    x  |  x              x
""",
        topic="visual-words", level=3),
    fill("An index covers 1,000,000 images. Each image contains 500 different visual words, and the vocabulary has "
         "100,000 words. On average, one word's list holds _____ images (digits only).", "5000",
         "Count all (image, word) entries first, then share them among the words.",
         "1,000,000 x 500 = 500 million entries, divided by 100,000 lists = 5,000 images per list. A query with 500 "
         "words reads about 2.5 million entries, so a larger vocabulary (shorter lists) also means faster queries.",
         topic="visual-words", level=3),
    mcq("In a photo of a house, one visual word (a brick patch) occurs 900 times. An image's score adds up its raw "
        "counts of the query's visual words. This photo beats photos that share ten different words with the query, as "
        "soon as the query has one brick patch. Which change treats the cause?",
        ["Damp the counts, for example by taking square roots",
         "Double the weight of each word that occurs repeatedly",
         "Remove every image in which any word is repeated",
         "Enlarge all of the images before counting patches"], 0,
        "Is the 900th brick as informative as the first one?",
        "Repeats of one patch are not independent evidence. Square roots turn 900 into 30 and 9 into 3, so the lead over "
        "a photo with 9 bricks falls from 100 times to 10 times. Dividing by the length of the vector limits it further, "
        "and the two are often used together. Removing images with repeats would remove most images.",
        topic="visual-words", level=4),
    # ---------------------------------------------------------------- image-embeddings
    mcq("What is an image embedding, as used in image search?",
        ["A list of numbers, placed so that similar images lie close",
         "A smaller copy of the image, kept so that it loads quickly",
         "A list of words, chosen so that text queries can match it",
         "A secret code, made so that no two images come out close"], 0,
        "The search will compare these for closeness.",
        "A trained network turns the image into a vector, and distance between vectors stands for difference "
        "between images. A code in which like images are not close, such as a file checksum, is useless for "
        "finding similar ones.",
        topic="image-embeddings", level=1),
    out("import numpy as np\n"
        "names = ['scooter', 'papaya', 'mango']\n"
        "stored = np.array([[0.0, 1.0], [0.7, 0.3], [0.9, 0.1]])\n"
        "query = np.array([1.0, 0.0])\n"
        "print(names[(stored @ query).argmax()])",
        ["mango", "papaya", "scooter", "0.9"], 0,
        "With this query, each score is simply the first number of the stored vector.",
        "The scores are 0.0, 0.7 and 0.9, so the best match is the mango. `argmax` gives the position of the "
        "largest score (2), and the list turns that position into a name.",
        question="The stored image whose vector gives the largest dot product with the query wins. What does this "
                 "print?",
        topic="image-embeddings", level=1),
    tf("Two photos of one cup from different angles can have very similar embeddings even though few of their "
       "pixels agree.", True,
       "What is the network rewarded for noticing: single pixels or content?",
       "Networks trained on image content learn to respond to shapes and parts and to ignore small changes of "
       "angle and light. This is the main gain over comparing pixels.",
       analogy="You recognise a friend's face from the side, although hardly anything lines up with the front view.",
       topic="image-embeddings", level=1),
    fill("For each photo, an index stores 1 vector for the whole picture and 8 vectors for regions of it. For "
         "50,000 photos it holds _____ vectors (digits only).", "450000",
         "How many vectors does one photo need in total?",
         "1 + 8 = 9 vectors per photo, and 9 x 50,000 = 450,000. Region vectors help to find small objects, but the "
         "index becomes nine times as large, and so does the work of an exact search.",
         topic="image-embeddings", level=2),
    tf("A network was trained so that a photo and its mirror image get nearly the same vector. Its vectors are a good "
       "choice for telling 'turn left' signs from 'turn right' signs.", False,
       "What does one of these signs look like in a mirror?",
       "In a mirror, a left arrow becomes a right arrow, and this training taught the network to treat the two as equal. "
       "What a network was trained to ignore is hard or impossible to search for later.",
       topic="image-embeddings", level=2),
    mcq("A shoe shop uses vectors from a network that was trained to name the type of an object. A photo of a blue "
        "running shoe brings back running shoes in every colour. What is the best explanation?",
        ["Naming the type never required the network to keep colour",
         "Colour is always lost when a photo is turned into numbers",
         "A vector can describe only one property of a photo at once",
         "The index compares shoes by product name and not by vector"], 0,
        "Think about what the network was, and was not, rewarded for.",
        "A blue and a red running shoe had the same training label, so the network was pushed to treat them alike. "
        "If colour matters, train on examples where it matters, or add a colour feature. Nothing about vectors "
        "in general forbids colour.",
        topic="image-embeddings", level=3),
    mcq("A brand looks for its logo in photos of shop shelves. The logo fills about 2% of each photo. A search with "
        "one vector per photo misses most shelves that show it. Which change addresses this most directly?",
        ["Store vectors for overlapping crops of each photo as well",
         "Store each photo's vector with more decimal places",
         "Store a vector for each photo after making it black and white",
         "Store only photos that were taken with a better camera"], 0,
        "What does the single vector mostly describe?",
        "The vector sums up the whole shelf, so the logo has little influence on it. In a crop around the logo it "
        "is the main content. The price is an index several times as large. The other changes still describe the "
        "whole shelf.",
        topic="image-embeddings", level=3),
    out("import numpy as np\n"
        "# 10 regions of a photo: 9 show a wall, 1 shows a clock\n"
        "wall, clock = [0.0, 1.0], [1.0, 0.0]\n"
        "regions = np.array([wall] * 9 + [clock])\n"
        "query = np.array([1.0, 0.0])               # a clock\n"
        "whole = regions.mean(axis=0)\n"
        "print(round(float(whole @ query), 2), (regions @ query).max())",
        ["0.1 1.0", "1.0 1.0", "0.9 1.0", "0.1 0.1"], 0,
        "What is the average of nine 0s and one 1? And what is the best single region?",
        "The averaged vector is [0.1, 0.9], which scores only 0.1 for the clock. The best region alone scores 1.0. "
        "Averaging hides a small object; taking the best region finds it.",
        question="A photo is scored for a query in two ways: by its average vector, and by its best region. What "
                 "does this print?",
        diagram="""
 +----+----+----+----+----+
 |wall|wall|wall|wall|wall|    average: 9/10 wall
 +----+----+----+----+----+
 |wall|wall|clck|wall|wall|    best region: clock
 +----+----+----+----+----+
""",
        topic="image-embeddings", level=3),
    mcq("Customers photograph shoes at home, on floors and carpets. The catalogue shows shoes on white. The search "
        "returns catalogue shoes of roughly the right colours, but rarely the same shoe. Which training pairs, "
        "treated as 'should be close', help most?",
        ["A customer's photo and the catalogue photo of the same shoe",
         "Two catalogue photos of one shoe on the same white background",
         "Two customers' photos of different shoes on the same carpet",
         "A catalogue photo and a slightly darker copy of that photo"], 0,
        "Which two things must be close when a real customer searches?",
        "The model must learn to ignore the home background and keep what identifies the shoe, so the pair has to "
        "cross from home photo to catalogue. Catalogue-only pairs never show the difference that causes the "
        "failure, and the carpet pair teaches the model to match backgrounds.",
        topic="image-embeddings", level=4),
    # ---------------------------------------------------------------- shared-space
    mcq("In a shared text-image space, how is a photo compared with a typed sentence?",
        ["Both become vectors of one length, which are compared directly",
         "The photo becomes a caption, which is compared word by word",
         "The sentence becomes a drawing, which is compared by pixels",
         "Both become file names, which are compared letter by letter"], 0,
        "'Shared space' means that both kinds of item are placed on one map.",
        "One encoder handles images and another handles text, and both give vectors in the same space, so a dot "
        "product or cosine compares them. Writing a caption first is another method: it searches in words, not in "
        "a shared space.",
        diagram="""
 photo ----> image encoder --> [0.2, 0.9, ...] \\
                                                 compare
 sentence -> text encoder  --> [0.3, 0.8, ...] /
""",
        topic="shared-space", level=1),
    tf("Even with a shared text-image space, a photo can be found by typed words only after someone has written a "
       "caption for it.", False,
       "What is stored for each photo, and what is computed from the query?",
       "The photo's vector comes from its pixels and the query's vector from its words. They are compared directly, "
       "so no caption is needed. This is the main attraction of a shared space.",
       topic="shared-space", level=1),
    out("images = {'day_train': [0.9, 0.2], 'night_sky': [0.0, 0.9],\n"
        "          'night_train': [0.6, 0.7]}\n"
        "text = [0.5, 0.5]                 # 'a train at night'\n"
        "score = {k: v[0] * text[0] + v[1] * text[1] for k, v in images.items()}\n"
        "print(sorted(score, key=score.get, reverse=True))",
        ["['night_train', 'day_train', 'night_sky']",
         "['night_sky', 'day_train', 'night_train']",
         "['day_train', 'night_train', 'night_sky']",
         "['night_train', 'night_sky', 'day_train']"], 0,
        "Each score is half of the sum of the image's two numbers.",
        "The scores are 0.55, 0.45 and 0.65, so night_train comes first, then day_train, then night_sky. A photo "
        "that fits both parts of the sentence beats photos that fit only one. The second option lists them from "
        "worst to best.",
        question="A sentence is compared with three stored images, best match first. What does this print?",
        topic="shared-space", level=1),
    out("import numpy as np\n"
        "labels = ['bus', 'cow', 'auto']\n"
        "T = np.array([[1.0, 0.0], [0.0, 1.0], [0.6, 0.8]])   # text vectors\n"
        "image = np.array([0.6, 0.8])\n"
        "scores = T @ image\n"
        "print(labels[scores.argmax()], round(float(scores.max()), 2))",
        ["auto 1.0", "cow 0.8", "bus 0.6", "auto 1.4"], 0,
        "Work out one dot product for each label.",
        "The scores are 0.6, 0.8 and 0.36 + 0.64 = 1.0, so the label is 'auto'. No classifier was trained for these "
        "three labels: this is zero-shot labelling, and a new label needs only one new text vector.",
        question="An image gets the label whose text vector scores highest. What does this print?",
        topic="shared-space", level=2),
    mcq("Images are labelled by comparing them with label texts in a shared space. Why can 'a photo of a crane, a "
        "kind of bird' work better than the single word 'crane'?",
        ["The added words tell the text encoder which meaning is intended",
         "The added words make the text vector as long as the image vector",
         "The added words tell the image encoder where it needs to look",
         "The added words raise the scores of all other labels as well"], 0,
        "The word 'crane' alone could also be a machine.",
        "The text encoder sees only the label text. More context moves the vector towards the bird and away from "
        "the building site, and a phrase is closer to the captions seen in training than a bare word. The length "
        "of the vector is fixed, and the image encoder never sees the text.",
        topic="shared-space", level=2),
    fill("Zero-shot labelling encodes each image once and each label text once, then compares the vectors. For 2,000 "
         "photos and 30 labels, the encoders run _____ times in total (digits only).", "2030",
         "Which part grows with photos times labels: encoding or comparing?",
         "2,000 image passes + 30 text passes = 2,030. The 2,000 x 30 = 60,000 comparisons are cheap dot products. A "
         "model that must read every image together with every label would need 60,000 full passes.",
         topic="shared-space", level=2),
    out("# scores for the typed query 'ripe mango'\n"
        "score = {'image of a mango': 0.31, 'image of a car': 0.12,\n"
        "         'caption: ripe mangoes': 0.88, 'caption: ripe papaya': 0.62}\n"
        "top = sorted(score, key=score.get, reverse=True)[:2]\n"
        "print([t.split()[0] for t in top])",
        ["['caption:', 'caption:']", "['caption:', 'image']", "['image', 'caption:']",
         "['image', 'image']"], 0,
        "Take the two highest scores, whatever kind of item they belong to.",
        "The two captions win, even the one about papayas, ahead of a correct mango photo. Here captions score "
        "higher than photos as a group, a gap found in many shared spaces. A mixed list is then ordered by kind of "
        "item first and by relevance second, so check the score ranges before you mix kinds.",
        question="One index holds images and captions from a shared space. What does this print?",
        topic="shared-space", level=2),
    mcq("You suspect that a text-image model notices which animals are in a photo, but not which one does what to the "
        "other. Which test checks this most directly?",
        ["Score one photo against two captions that swap the roles",
         "Score one photo against its caption and a random caption",
         "Score one caption against photos of different animals",
         "Score one caption twice and compare the two results"], 0,
        "The right and the wrong choice should differ in the relation and in nothing else.",
        "'A dog chasing a cat' and 'a cat chasing a dog' have the same words and the same animals, so only the relation "
        "can decide. Against a random caption, spotting a dog and a cat is enough. That is also why training on random "
        "mismatches gives a model little reason to learn relations.",
        diagram="""
 photo: a dog chases a cat
   "a dog chasing a cat"    0.31
   "a cat chasing a dog"    0.31   roles make no difference
   "a bowl of rice"         0.05   easy, proves little
""",
        topic="shared-space", level=3),
    mcq("A search built on a shared text-image space returns crowded beaches for 'beach with no people', however the "
        "request is worded. Which design turns the 'no' into a separate check of each photo?",
        ["Search for 'beach', then drop photos where a detector finds people",
         "Search for 'beach with no people', and return more of the results",
         "Search for 'people', then return the photos with the lowest scores",
         "Search for 'empty', then keep the photos with the highest scores"], 0,
        "The word 'people' is in the query. Where does it pull the vector?",
        "The noun 'people' can pull the query vector towards crowded beaches more than 'no' pushes it away. A detector "
        "answers yes or no for each photo; it makes mistakes too, but these can be measured and its threshold tuned. "
        "The lowest scores for 'people' are photos of anything at all, and 'empty' has lost the beach.",
        topic="shared-space", level=4),
    mcq("One search box covers photos and captions in a shared space. For typed queries, correct captions score "
        "about 0.8 and correct photos about 0.3. Users almost never see a photo. Which change is the soundest?",
        ["Rank photos and captions separately, then merge by rank",
         "Remove from both lists every item that scores below 0.5",
         "Scale all the vectors to length 1 again, then sort by score",
         "Multiply every score by the same number, then sort by score"], 0,
        "Is 0.3 a bad score for a photo?",
        "The two kinds of item have different score ranges, so scores can be compared only within a kind. Merging "
        "by rank (or rescaling each kind on its own) respects that. A cut at 0.5 removes every photo, and scaling "
        "that treats both kinds alike keeps the order as it was.",
        topic="shared-space", level=4),
    # ---------------------------------------------------------------- contrastive
    mcq("Which training data is used to teach an image encoder and a text encoder to share one space by contrast?",
        ["Many images, each with a text that goes with it",
         "Many images, each with a smaller copy of itself",
         "Many sentences, each with a translation of it",
         "Many images, each with the date it was taken"], 0,
        "The model has to learn which picture and which words belong together.",
        "Image-text pairs show the model what should be close. The mismatches come from combining an image with the "
        "texts of other pairs. Copies of an image or translations involve only one kind of data, so they cannot "
        "link pictures to language.",
        topic="contrastive", level=1),
    fill("A batch holds 6 photos and their 6 captions. Every photo is compared with every caption. Of the 36 "
         "similarities, _____ belong to pairs that do not match (a whole number).", "30",
         "How many of the 36 are true pairs?",
         "Each photo has one caption of its own, so 6 of the 36 are true pairs and 36 - 6 = 30 are mismatches. "
         "Training pushes the 6 up and the 30 down.",
         diagram="""
      c1 c2 c3 c4 c5 c6
 p1   +  -  -  -  -  -
 p2   -  +  -  -  -  -        + : 6 true pairs
 p3   -  -  +  -  -  -        - : 30 mismatches
 p4   -  -  -  +  -  -
 p5   -  -  -  -  +  -
 p6   -  -  -  -  -  +
""",
         topic="contrastive", level=1),
    out("import numpy as np\n"
        "# rows: photos 0-2, columns: captions 0-2\n"
        "S = np.array([[0.9, 0.1, 0.2],\n"
        "              [0.3, 0.8, 0.1],\n"
        "              [0.2, 0.7, 0.4]])\n"
        "print(np.argsort(-S[:, 1]).tolist())",
        ["[1, 2, 0]", "[1, 0, 2]", "[0, 2, 1]", "[2, 1, 0]"], 0,
        "`S[:, 1]` is one column. `argsort` of the negative values lists positions from largest to smallest.",
        "Column 1 holds 0.1, 0.8 and 0.7, so the photos come in the order 1, 2, 0. A column answers 'which photo fits "
        "this text?'. A row answers 'which text fits this photo?': row 1 would give [1, 0, 2]. Training uses both "
        "directions, because both searches are wanted.",
        question="The table holds similarities of photos and captions. A user types caption 1 to search the photos. What "
                 "does this print?",
        topic="contrastive", level=2),
    mcq("A photo shows an auto-rickshaw in the rain. It was collected from a web page together with some text. Which "
        "text is the LEAST useful as the training caption for this photo?",
        ["Best prices, free delivery, order now",
         "Auto-rickshaw on a wet Kochi street",
         "Rainy evening traffic in the old town",
         "Yellow and black auto in heavy rain"], 0,
        "Which text would fit thousands of unrelated pictures equally well?",
        "The sales text says nothing about the picture, so pulling the two together teaches a false link. The other "
        "three each mention something visible. Large web collections are filtered for this reason, often by "
        "dropping pairs whose image and text barely agree under an earlier model.",
        topic="contrastive", level=2),
    tf("One network was trained only on photos, another only on sentences, and both give vectors of 512 numbers. A high "
       "dot product between a photo's vector and a sentence's vector therefore means that they match.", False,
       "Has anything ever told the two networks to agree?",
       "Equal length only makes the sum possible. Each network arranged its space in its own way, so number 7 of one "
       "vector has nothing to do with number 7 of the other. Training on matching image-text pairs is what lines the two "
       "spaces up.",
       analogy="Two city maps of the same paper size: square C4 on one says nothing about square C4 on the other.",
       topic="contrastive", level=2),
    out("import numpy as np\n"
        "# exp(similarity / temperature); rows: photos, columns: captions\n"
        "E = np.array([[6.0, 2.0],\n"
        "              [4.0, 2.0]])\n"
        "photo_to_text = E[0, 0] / E[0].sum()\n"
        "text_to_photo = E[0, 0] / E[:, 0].sum()\n"
        "print(float(photo_to_text), float(text_to_photo))",
        ["0.75 0.6", "0.6 0.75", "0.75 0.75", "0.43 0.43"], 0,
        "The first ratio divides by a row total, the second by a column total.",
        "Row 0 adds up to 8, so photo 0 picks its caption with probability 6/8 = 0.75. Column 0 adds up to 10, so "
        "caption 0 picks its photo with probability 6/10 = 0.6. The usual loss averages both directions. Dividing "
        "by the whole table (14) would give 0.43, and that is not what is done.",
        question="Pair 0 is scored in both directions by a contrastive loss. What does this print?",
        diagram="""
           cap 0   cap 1
 photo 0     6       2     row total 8   -> 6/8
 photo 1     4       2
 col total  10             -> 6/10
""",
        topic="contrastive", level=3),
    mcq("A text-image model was trained on random batches of web photos. It tells mangoes from buses easily but mixes "
        "up Alphonso and Kesar mangoes. The captions do name the variety. Which batches would teach the difference "
        "best?",
        ["Batches with many mango varieties, each with its own caption",
         "Batches with one mango photo among photos of buses and temples",
         "Batches with many mango photos that all have the caption 'mango'",
         "Batches with several copies of one mango photo and its caption"], 0,
        "When is knowing 'it is a mango' not enough to pick the right caption?",
        "In a random batch, 'some mango' is enough to find the right caption, so nothing pushes the model further. "
        "If the wrong captions name other varieties, it must use the finer detail. With one caption for all, or "
        "with copies, there is no difference to learn.",
        topic="contrastive", level=3),
    out("photos = ['cow', 'bus', 'kite', 'bat']\n"
        "captions = ['a cow', 'a bus', 'a kite', 'a bat']\n"
        "captions = sorted(captions)          # bug: photos are not reordered\n"
        "print([p in c for p, c in zip(photos, captions)])",
        ["[False, True, False, False]", "[True, True, True, True]", "[False, False, False, False]",
         "[False, True, True, False]"], 0,
        "Write the sorted captions under the photos.",
        "Sorted, the captions are 'a bat', 'a bus', 'a cow', 'a kite', against the photos cow, bus, kite, bat: only "
        "the bus is still in place. Nothing crashes and training goes on, but the diagonal now teaches "
        "false pairs. Checking a few pairs by eye before training catches this.",
        question="A data loader sorts the captions of a batch. For which positions do photo and caption still "
                 "belong together?",
        topic="contrastive", level=3),
    mcq("During training, a text-image model picks the right caption for 95% of photos within batches of 256 pairs. "
        "In a test, it must pick the right caption for new photos out of 1,000,000 and gets 20%. Does this prove "
        "that something is broken?",
        ["No, because a million captions include far more close rivals",
         "No, because captions of new photos can never be ranked well",
         "Yes, because the share must stay equal for any number of rivals",
         "Yes, because a test over more captions should be the easier one"], 0,
        "How many wrong captions must the right one beat in each case?",
        "In a batch, the right caption beats 255 random rivals; in the test it must beat 999,999, some of which "
        "describe the photo almost as well. A fall is expected even without overfitting. To look for a fault, "
        "compare training and new photos with the same number of candidates.",
        analogy="Finding your friend among 20 people in a room, and then in a full cricket stadium.",
        topic="contrastive", level=4),
    mcq("Half of the training photos come from a news agency: each has its watermark, and each caption begins with a "
        "city and a date. The other half are blog photos with casual captions. Matching in training batches improves "
        "quickly, but the vectors are poor at telling scenes apart. Which habit of the model would explain both?",
        ["It pairs the watermark with the agency's caption style",
         "It pairs every caption with the photos of its own city",
         "It treats the photos and captions as one kind of input",
         "It ignores the watermark, as it appears in many photos"], 0,
        "Find something that rules out half of the wrong captions without understanding the scene.",
        "Watermark goes with 'city, date', no watermark goes with casual text: this shortcut removes about half of "
        "the rivals at once. Batches drawn from a single source, or removing the watermark and the fixed opening, "
        "take the shortcut away and leave only the content.",
        analogy="A pupil who matches essays to authors by the colour of the ink: quick success, no reading.",
        topic="contrastive", level=4),
    # ---------------------------------------------------------------- audio
    mcq("What does a spectrogram of a sound show?",
        ["How strong each pitch is at each moment",
         "How loud the whole sound is at each moment",
         "Which word is being spoken at each moment",
         "Which device recorded it at each moment"], 0,
        "It is a picture with two axes: time, and one more.",
        "Time runs along one axis, frequency (heard as pitch) along the other, and the brightness gives the "
        "strength. Overall loudness alone would be a single curve. Words are not in it directly; a recogniser has "
        "to work them out.",
        analogy="Sheet music written by a machine: which notes sound when, with darker ink for louder notes.",
        topic="audio", level=1),
    mcq("A cafe plays a song from a recording, with people talking over it. An app must say exactly which recording "
        "it is. Which feature fits best?",
        ["An audio fingerprint, matched against stored recordings",
         "An audio embedding, matched against songs of the same mood",
         "A transcript of the people talking, matched against titles",
         "The length of the clip, matched against the song lengths"], 0,
        "The app needs this one recording, not something like it.",
        "A fingerprint stores details of one recording, chosen so that enough of them survive noise. An embedding "
        "would bring back songs that sound similar, which does not answer 'exactly which one?'.",
        topic="audio", level=1),
    out("import numpy as np\n"
        "# rows: low, middle, high pitch; columns: 3 moments in time\n"
        "spec = np.array([[0, 0, 7],\n"
        "                 [0, 6, 0],\n"
        "                 [5, 0, 0]])\n"
        "print(spec.argmax(axis=0).tolist())",
        ["[2, 1, 0]", "[0, 1, 2]", "[5, 6, 7]", "[7, 6, 5]"], 0,
        "For each moment (column), which row holds the strongest value?",
        "The strongest row is 2 (high), then 1 (middle), then 0 (low): the tone falls. [5, 6, 7] are the strengths "
        "themselves, not the rows in which they occur.",
        question="In a tiny spectrogram, which row is strongest at each moment? What does this print?",
        topic="audio", level=1),
    tf("An audio fingerprint built to recognise one exact recording will normally also match a new version of the "
       "song by another singer.", False,
       "Are the fine details of the sound the same in both versions?",
       "The new version has another voice, timing and instruments, so the peaks fall in other places. Finding cover "
       "versions needs a feature that follows the melody or harmony, or an embedding trained on pairs of versions.",
       topic="audio", level=2),
    out("import numpy as np\n"
        "t = np.arange(8) / 8                   # 8 samples in one second\n"
        "wave = np.sin(2 * np.pi * 3 * t)       # 3 cycles per second\n"
        "strength = np.abs(np.fft.rfft(wave))   # for 0, 1, 2, ... cycles\n"
        "print(len(strength), strength.argmax())",
        ["5 3", "8 3", "5 8", "3 5"], 0,
        "The list starts at 0 cycles and ends at half the number of samples. Where is the energy?",
        "`rfft` returns the strengths for 0 to 4 cycles per second: 5 values. The wave has 3 cycles per second, so "
        "entry 3 is the largest. A spectrogram is this step repeated for one short window after another.",
        question="`np.fft.rfft` measures how much of each frequency a wave contains. What does this print?",
        topic="audio", level=2),
    fill("A recording has 16,000 samples per second. A spectrogram cuts it into windows of 400 samples that do not "
         "overlap. A clip of 2 seconds gives _____ windows (a whole number).", "80",
         "First find the number of samples in the clip.",
         "2 x 16,000 = 32,000 samples, and 32,000 / 400 = 80 windows, one column of the spectrogram each. Each window "
         "covers 25 milliseconds. In practice windows usually overlap, which gives more columns.",
         topic="audio", level=2),
    out("# what the speech recogniser wrote for two calls;\n"
        "# in both, the caller said 'indiranagar'\n"
        "calls = {'c1': 'power cut in india nagar',\n"
        "         'c2': 'refund for indiranagar order'}\n"
        "print([c for c, text in calls.items() if 'indiranagar' in text.split()])",
        ["['c2']", "['c1', 'c2']", "['c1']", "[]"], 0,
        "The search sees the written text, not the sound.",
        "In c1 the place name was written as 'india nagar', so a word match misses it. Rare names are a common "
        "victim, since the recogniser met them seldom in training. Searching by sound-alike spelling, or in the recogniser's other "
        "guesses, brings back some of the lost calls.",
        topic="audio", level=2),
    out("# fingerprint code -> second at which it occurs\n"
        "stored = {'k1': 40, 'k2': 43, 'k3': 47, 'k4': 90}\n"
        "clip = {'k1': 0, 'k2': 3, 'k3': 7, 'k4': 9}\n"
        "print([stored[c] - clip[c] for c in clip])",
        ["[40, 40, 40, 81]", "[40, 43, 47, 90]", "[40, 46, 54, 99]", "[0, 3, 7, 9]"], 0,
        "Subtract, code by code.",
        "Three codes agree that the clip starts 40 seconds into the recording; the fourth is a chance match. Many "
        "codes with one common time offset are strong evidence for the recording. Codes that match at scattered "
        "offsets are not.",
        question="A clip shares four fingerprint codes with a stored recording. What does this print?",
        diagram="""
 recording  0 ........ 40 43  47 ............ 90
 clip                   0  3   7 9
 offset                40 40  40              81
""",
        topic="audio", level=3),
    mcq("Recogniser A gets 8% of all words wrong and misses most product names. Recogniser B gets 11% wrong but "
        "writes nearly all product names correctly. Users search recorded calls by product name. Which one suits "
        "the search better?",
        ["B, because it is right on the words that people search for",
         "B, because more wrong words give the index more to match",
         "A, because fewer wrong words always give a better search",
         "A, because product names are only a small part of the words"], 0,
        "Which errors would a user of this search notice?",
        "Word error rate counts every word equally, but a search depends on the words in the queries. B's extra "
        "errors fall on words nobody searches for. Measure the recogniser on the terms from real queries, not only "
        "on all words.",
        topic="audio", level=3),
    mcq("Uploaders avoid a music fingerprint check by playing songs 5% faster, which raises every pitch by 5% too. "
        "The fingerprint stores the exact frequencies of peaks and the exact times between them. Which change makes "
        "it robust to this trick?",
        ["Store ratios between peak frequencies and between time gaps",
         "Store more peaks, each with its exact frequency and time",
         "Store the peak frequencies and time gaps with more decimals",
         "Store only the loudest peak, with its exact frequency"], 0,
        "Every frequency is multiplied by 1.05. What stays the same when two of them are divided?",
        "If all frequencies are multiplied by 1.05, the ratio of any two is unchanged, and the same holds for time "
        "gaps, which are all divided by 1.05. More peaks or more decimals store more values that are all wrong by "
        "5%. The price is that ratios are less specific, so more codes must agree.",
        topic="audio", level=4),
    # ---------------------------------------------------------------- video
    mcq("In video search, what is a 'shot'?",
        ["A run of frames that was filmed without a cut",
         "A single still frame that was saved as a picture",
         "A run of scenes that all share the same place",
         "A short clip that was marked by one of the viewers"], 0,
        "It begins when the camera starts and ends when the picture jumps to another view.",
        "A shot lies between two cuts. Several shots together may form a scene, such as a conversation filmed from "
        "two sides. One still frame that stands for a shot is a keyframe.",
        diagram="""
 frames: a a a a | b b b | a a | c c c c
                cut     cut   cut
 4 shots; the first and the third show the same view
""",
        topic="video", level=1),
    fill("A video has 25 frames per second. One minute of it has _____ frames (a whole number).", "1500",
         "Frames per second times the number of seconds.",
         "25 x 60 = 1,500 frames for one minute, or 90,000 for one hour. Indexing every one of them would mostly "
         "store the same picture again and again.",
         topic="video", level=1),
    tf("Indexing one frame per shot instead of all frames saves a lot of work, because the frames within one shot "
       "often look much alike.", True,
       "Compare one frame with the frame 1/25 of a second later.",
       "A shot of 4 seconds has about 100 frames that are often nearly equal. One keyframe usually covers what is "
       "visible, at about 1% of the cost. Long shots with much movement need several.",
       analogy="Photographing each page of a book once, not each page a hundred times.",
       topic="video", level=1),
    out("import numpy as np\n"
        "# average brightness of 8 frames in a row\n"
        "b = np.array([50, 52, 51, 120, 121, 119, 30, 31])\n"
        "jumps = np.abs(np.diff(b)) > 40\n"
        "print(jumps.sum() + 1)",
        ["3", "2", "4", "8"], 0,
        "Find the large jumps. Each of them ends one shot and starts the next.",
        "Two changes exceed 40: from 51 to 120 and from 119 to 30. Two cuts divide the frames into three shots. "
        "The answer 2 counts the cuts, not the shots.",
        question="A new shot starts wherever the brightness jumps by more than 40. The code counts the shots. What "
                 "does it print?",
        topic="video", level=2),
    out("seconds = 40 * 3600              # 40 hours of video\n"
        "every_frame = seconds * 25       # 25 frames per second\n"
        "sampled = seconds // 4           # one frame every 4 seconds\n"
        "print(every_frame, every_frame // sampled)",
        ["3600000 100", "3600000 4", "3600000 25", "144000 100"], 0,
        "How many frames go by in 4 seconds?",
        "40 hours hold 144,000 seconds and 3,600,000 frames. One frame per 4 seconds replaces 4 x 25 = 100 frames, "
        "so the index is 100 times smaller. The risk is missing something that is visible for less than 4 "
        "seconds.",
        topic="video", level=2),
    mcq("A video index stores the embedding of one still frame per shot. Which query is it least able to answer?",
        ["A door that is opened, not one that is closed",
         "A red bus that is parked in front of a temple",
         "A bowl of fruit that is placed on a white table",
         "A narrow street that is wet from recent rain"], 0,
        "For which query would one photo not be enough for you?",
        "A still frame of a half-open door looks the same whether the door is opening or closing. Order in time "
        "needs several frames, or a model that takes a short clip as input. The other three describe things that a "
        "single picture shows.",
        topic="video", level=2),
    mcq("A cut detector compares each frame with the one before it and reports a cut when the change is above a "
        "threshold. It misses places where one scene slowly fades into the next over two seconds. Why?",
        ["Each single step of the fade is small, though the total is large",
         "The two scenes have equal colours, so there is nothing to see",
         "The detector skips frames while the brightness is changing",
         "The threshold is so low that every frame counts as a cut"], 0,
        "Divide one big change over about 50 frames.",
        "Spread over 50 frames, the change per step stays under the threshold. Comparing frames that are further "
        "apart, for example one second, or adding up small changes, reveals the fade. Lowering the threshold alone "
        "brings false cuts from ordinary movement.",
        diagram="""
 cut:   20 20 20 90 90 90     largest step 70
 fade:  20 30 40 50 60 70     largest step 10, total 50
""",
        topic="video", level=3),
    out("hits = [10, 11, 12, 40, 41, 90]      # seconds that match the query\n"
        "moments = [[hits[0], hits[0]]]\n"
        "for t in hits[1:]:\n"
        "    if t - moments[-1][1] <= 2:\n"
        "        moments[-1][1] = t           # extend the last moment\n"
        "    else:\n"
        "        moments.append([t, t])\n"
        "print(moments)",
        ["[[10, 12], [40, 41], [90, 90]]", "[[10, 12], [40, 41]]", "[[10, 41], [90, 90]]",
         "[[10, 11], [12, 40], [41, 90]]"], 0,
        "A hit joins the last moment if it comes at most 2 seconds after that moment's end.",
        "10, 11 and 12 join into one moment, 40 and 41 into a second, and 90 stands alone. The user gets three "
        "places to jump to instead of six almost equal results.",
        topic="video", level=3),
    fill("An archive has 10,000 hours of video. One frame every 2 seconds is encoded, and the encoder handles 200 "
         "frames per second. Encoding the archive takes _____ hours (a whole number).", "25",
         "10,000 hours x 3,600 seconds, then one frame for every 2 of those seconds.",
         "36,000,000 seconds / 2 = 18,000,000 frames. At 200 per second that takes 90,000 seconds = 25 hours. All "
         "frames at 25 per second would be 50 times as many: 1,250 hours of encoding.",
         topic="video", level=3),
    mcq("A video search keeps one keyframe per detected shot. It works well for films. On footage from fixed "
        "security cameras, almost nothing can be found. What is the reason?",
        ["The camera never cuts, so a whole day counts as one shot",
         "The camera never moves, so its frames have no visible content",
         "The footage has no sound, so its keyframes cannot be encoded",
         "The footage has too many cuts, so its shots are far too short"], 0,
        "What decides how many keyframes a video gets?",
        "Keyframes follow the cuts, and a fixed camera has none, so one frame stands for a full day. Sampling at "
        "fixed times, or keeping a frame whenever something in the view changes, suits such footage. A limit on "
        "the length of a shot is a cheap safeguard.",
        topic="video", level=4),
    mcq("A site has 5,000 recorded technical talks. Users type a topic and want to jump to the minute where it is "
        "explained. The picture is mostly a speaker and a screen with text. Which index gives the most for its cost?",
        ["Transcripts with times, plus the text on screen when it changes",
         "Image embeddings of every frame, plus the colours of each frame",
         "One keyframe for each shot, plus the length of each shot",
         "Audio fingerprints of each talk, plus the title of each file"], 0,
        "Where in these videos is the topic actually expressed?",
        "The meaning is in the speech and in the text on the screen, and both can be indexed cheaply as words with "
        "times. Most frames look alike (a person, a screen), so image vectors separate the topics poorly at a high "
        "cost, and a fingerprint only recognises a recording.",
        topic="video", level=4),
    # ---------------------------------------------------------------- fusion
    mcq("A video search uses both the pictures and the speech. What does 'late fusion' of these two signals mean?",
        ["Each signal gets its own score, and the scores are combined",
         "The features are joined first, and one model scores them all",
         "One signal is chosen for each query, and the other is ignored",
         "The speech is searched only after the pictures have failed"], 0,
        "'Late' refers to the point at which the signals meet.",
        "In late fusion the signals meet at the end, as scores. Joining the features before one model decides is "
        "early fusion.",
        diagram="""
 late:   picture -> score \\
                           + -> final
         speech  -> score /

 early:  picture + speech -> one model -> final
""",
        topic="fusion", level=1),
    fill("A product's photo scores 50 for a query and its description scores 100. The final score is a weighted "
         "average with weight 0.6 for the photo and 0.4 for the description. It is _____ (a whole number).", "70",
         "Multiply each score by its weight, then add.",
         "0.6 x 50 + 0.4 x 100 = 30 + 40 = 70. A plain average would give 75; the larger weight on the photo pulls "
         "the result towards the photo's lower score.",
         topic="fusion", level=1),
    mcq("In a cooking video, the cook says 'now add this' while putting turmeric into the pan. A user searches for "
        "'adding turmeric'. Which signal can find this moment?",
        ["The pictures, because the word is never spoken",
         "The transcript, because the cook is speaking",
         "The loudness, because the pan makes a noise",
         "The run time, because the step comes early"], 0,
        "Read what the cook actually says.",
        "The transcript has only 'now add this', so a search in the speech finds nothing. The yellow powder can be "
        "seen. At another moment the cook may name an ingredient that is out of view, and then speech is the one "
        "that helps. That is why signals are combined.",
        topic="fusion", level=1),
    tf("Giving a photo without a caption a caption score of 0 treats it like a photo whose caption was read and did "
       "not match.", True,
       "What does a score of 0 say about a caption that does exist?",
       "Both photos end up with the same 0, although for one of them nothing is known. The photo without a caption "
       "is pushed down for having no text, not for being a poor match.",
       analogy="A pupil who was ill on the day of the test and is given 0 marks instead of 'absent'.",
       topic="fusion", level=2),
    out("scores = [0.9, None]          # picture 0.9, clip has no sound\n"
        "with_zero = sum(s or 0 for s in scores) / 2\n"
        "have = [s for s in scores if s is not None]\n"
        "present_only = sum(have) / len(have)\n"
        "print(with_zero, present_only)",
        ["0.45 0.9", "0.9 0.9", "0.45 0.45", "0.9 0.45"], 0,
        "The first average divides by 2, the second by the number of scores that exist.",
        "Counting the missing sound as 0 gives 0.9 / 2 = 0.45, which would lose to a clip with 0.5 and 0.5. "
        "Averaging what is present keeps 0.9. That has a risk of its own: the clip is now judged on less evidence.",
        question="A silent clip is scored in two ways. What does this print?",
        topic="fusion", level=2),
    out("# match scores for minutes 0, 1 and 2 of two videos\n"
        "pic = {'A': [9, 1, 0], 'B': [0, 7, 1]}\n"
        "speech = {'A': [0, 1, 9], 'B': [1, 8, 0]}\n"
        "whole = {v: max(pic[v]) + max(speech[v]) for v in pic}\n"
        "moment = {v: max(p + s for p, s in zip(pic[v], speech[v]))\n"
        "          for v in pic}\n"
        "print(max(whole, key=whole.get), max(moment, key=moment.get))",
        ["A B", "B A", "A A", "B B"], 0,
        "`whole` may take its two best scores from different minutes. `moment` may not.",
        "Per video, A has 9 + 9 = 18 and B has 7 + 8 = 15, so A wins. Per minute, the best of A is 9 and the best of B is "
        "7 + 8 = 15, so B wins. If the user wants one moment that is both seen and spoken about, fuse the signals per "
        "moment first and pick the best moment afterwards.",
        question="Picture and speech scores are fused per video and then per minute. What does this print?",
        diagram="""
 minute       0    1    2
 A picture    9    1    0
 A speech     0    1    9     best minute: 9
 B picture    0    7    1
 B speech     1    8    0     best minute: 15
""",
        topic="fusion", level=3),
    mcq("Which task gains the most from early fusion (one model that sees all the signals together), compared with "
        "late fusion of separate scores?",
        ["Telling whether the person on screen is the one speaking",
         "Finding a film by its title or by the colours of its poster",
         "Finding a song by its lyrics or by the picture on its cover",
         "Finding a photo by its caption or by the day it was taken"], 0,
        "In which task is neither signal enough, even with a perfect score of its own?",
        "Whether lips and sound go together can be seen only by looking at both at the same time. A score for the "
        "picture alone and a score for the sound alone cannot hold that. In the 'or' tasks each signal can find "
        "the item by itself, which suits late fusion.",
        topic="fusion", level=3),
    mcq("An early-fusion model was trained only on clips that have both picture and sound. In use, a third of the "
        "clips are silent; their sound features are filled with zeros, and the results are poor. Which change to the "
        "training prepares the model best?",
        ["Hide the sound of randomly chosen clips during training",
         "Train for more epochs on the clips that have both signals",
         "Remove from training the clips whose sound is very quiet",
         "Fill the missing sound with random numbers when in use"], 0,
        "Has the model ever met an all-zero sound input?",
        "An all-zero input never occurred in training, so what the model does with it is not controlled. Hiding a "
        "signal at random (modality dropout) teaches it to rely on the picture when the sound is missing, "
        "provided the gap is filled in the same way in training and in use. More "
        "epochs on complete clips can even deepen the dependence on both.",
        topic="fusion", level=4),
    mcq("A search fuses an image embedding with the title. A third signal is added: captions that a model writes "
        "from the same image. Where the image embedding is wrong, the third signal rarely helps. Why?",
        ["It comes from the same pixels, so it often shares the mistakes",
         "It is a text, so it repeats what is already in the title",
         "It is a third score, so its weight in the sum is always zero",
         "It was written by a model, so the word index leaves it out"], 0,
        "When does a second opinion help: when it is a copy, or when it is independent?",
        "Fusion gains most when signals fail on different items. If a photo is dark or cropped badly, the vector and "
        "the generated caption both suffer. The caption can still add precise words, but it is not independent "
        "evidence. Check the overlap of the errors, not only the quality of each signal.",
        analogy="Asking two people who read the same newspaper is not the same as asking two witnesses.",
        topic="fusion", level=4),
    # ---------------------------------------------------------------- eval-risks
    fill("All ten results on a page fit the query, but six of them are copies of one photo. The other four are all "
         "different. The page shows _____ different photos (a whole number).", "5",
         "How many different pictures would you notice while looking at the page?",
         "1 + 4 = 5 different photos. Precision for the page is 10 out of 10, although half of the page is wasted, so "
         "it is worth counting distinct results as well.",
         topic="eval-risks", level=1),
    tf("A search over people's faces or voices needs stricter privacy rules than a search over landscapes.", True,
       "What can be learned from a match in each case?",
       "A face or a voice points to one person, who may never have agreed to be searchable, and it cannot be changed "
       "like a password. Consent, limits on use and deletion have to be settled before such a search is built.",
       topic="eval-risks", level=1),
    mcq("An apple has a paper note stuck on it that says 'laptop'. A model trained on images with captions labels the "
        "photo 'laptop'. With the note removed, it says 'apple'. What is the best explanation?",
        ["It also responds to words that are visible in a photo",
         "It has never seen a photo of an apple in its training",
         "It reads the file name of a photo and not its pixels",
         "It gives every photo the first label in the list"], 0,
        "What do captions often share with signs and packages in web photos?",
        "In web data, writing in a picture often agrees with its caption (shop signs, book covers), so using it paid "
        "off during training. Here the writing is false and still pulls the image towards 'laptop'. How "
        "strong the effect is differs between models, so test yours with pictures like this one.",
        topic="eval-risks", level=2),
    out("import numpy as np\n"
        "def code(img):                     # 1 where brighter than average\n"
        "    return img > img.mean()\n"
        "photo = np.array([[10, 200], [220, 30]])\n"
        "lighter = photo + 15\n"
        "mirrored = photo[:, ::-1]\n"
        "print((code(photo) != code(lighter)).sum(),\n"
        "      (code(photo) != code(mirrored)).sum())",
        ["0 4", "4 0", "0 0", "4 4"], 0,
        "Adding 15 to every pixel adds 15 to the average too. What does a mirror do to each row?",
        "The lighter copy keeps the same pattern of above and below average, so no position differs. Mirroring swaps "
        "the columns, and here all 4 positions change. A simple hash finds lighter or resized copies but misses "
        "mirrored ones, unless the mirrored version is hashed as well.",
        question="Copies of a photo are detected by comparing short codes. The code counts the positions that "
                 "differ. What does it print?",
        topic="eval-risks", level=2),
    mcq("In a photo collection, captions of women in white coats often say 'nurse', and captions of men in the same "
        "coats say 'doctor'. A text-image model is trained on them. What is the likely effect on the query 'doctor'?",
        ["Women doctors come up less often than their real share",
         "Men doctors come up less often than their real share",
         "Women and men come up equally, as the coats are the same",
         "Neither comes up, as the captions contradict each other"], 0,
        "Which photos did the word 'doctor' go with during training?",
        "The model learns which images go with the word, and in these captions 'doctor' mostly goes with men. The "
        "images are fine; the wording is skewed. Check results for such queries group by group, and repair the "
        "captions or balance the training data.",
        topic="eval-risks", level=2),
    out("right = {'accent A': 864, 'accent B': 50}\n"
        "total = {'accent A': 900, 'accent B': 100}\n"
        "overall = sum(right.values()) / sum(total.values())\n"
        "print(round(overall, 2), right['accent B'] / total['accent B'])",
        ["0.91 0.5", "0.73 0.5", "0.91 0.96", "0.5 0.91"], 0,
        "Add up all correct answers and divide by all queries. Then look at accent B alone.",
        "914 of 1,000 queries work, 0.91 overall, while accent B gets only 0.5. The large group hides the small one. "
        "0.73 is the plain mean of the two rates (0.96 and 0.5), a fairer single number, but the two rates side by "
        "side say more.",
        question="A voice search is tested on two accents. What does this print?",
        topic="eval-risks", level=3),
    mcq("A test set has 5,000 photos, each with one caption. For each caption used as a query, only its own photo "
        "counts as correct. For 'a dog running on grass', the system returns another photo of a dog running on "
        "grass, and this counts as an error. What does this do to the measured quality?",
        ["It is too low, since other photos that fit count as wrong",
         "It is too high, since every caption has at least one photo",
         "It is exact, since each caption was written for one photo",
         "It is useless, since photos cannot be judged by captions"], 0,
        "Would a user call this result an error?",
        "With general captions, several photos are right but only one is marked so. The score is still handy for "
        "comparing systems on the same set, but it understates what users see. Judging a sample of the 'errors' by "
        "hand shows how large the effect is.",
        topic="eval-risks", level=3),
    fill("A face search compares one photo with a gallery of 1,000,000 other people, none of whom is the person in "
         "the photo. The false-match rate is 1 in 100,000 comparisons. On average, _____ people are matched wrongly "
         "(a whole number).", "10",
         "Expected number = number of comparisons x chance of an error in each.",
         "1,000,000 / 100,000 = 10 wrong matches for a single search. An error rate that sounds tiny for one "
         "comparison becomes a list of innocent people when the gallery is large.",
         topic="eval-risks", level=3),
    tf("Deleting all face photos and keeping only their embeddings removes the privacy risk, because an embedding is "
       "just a list of numbers.", False,
       "What was the face embedding made for?",
       "A face embedding is made to recognise the person: a new photo of them is meant to match it. A likeness of the "
       "face can sometimes be reconstructed from it too. Treat embeddings of faces and voices as personal data: protect "
       "them, limit their use, and delete them together with the photo or recording.",
       topic="eval-risks", level=3),
    mcq("A face search over 1,000,000 people always returns the best match with its score. An investigator wants to "
        "treat a high best score as proof of identity. What is the strongest objection?",
        ["In so large a gallery, some stranger is likely to score high",
         "In so large a gallery, the right person always scores low",
         "The score is a cosine, and a cosine cannot be above one half",
         "The best match changes each time that the search is repeated"], 0,
        "Imagine that the person is not in the gallery at all. What does the search return?",
        "The search returns the most similar face, whoever that is, and the maximum over a million strangers can be "
        "high. The result is a lead that needs independent evidence. The same score means much more in a check "
        "against one claimed identity than as the best of a million.",
        topic="eval-risks", level=4),
    mcq("On a marketplace ranked by a text-image model, sellers put tiny words such as 'gift, phone, shoes' into their "
        "product pictures, and these items now appear for unrelated queries. Honest pictures often contain text too "
        "(book covers, packets). Which check finds items that rank only because of the writing, and spares the rest?",
        ["Score each picture again with its text hidden and review big drops",
         "Remove every item whose picture contains any text that can be read",
         "Raise the weight of the picture's score against that of the title",
         "Use pictures of a higher resolution so that small text is clearer"], 0,
        "Change one thing about the picture and see whether the score follows.",
        "If the score for an unrelated query falls once the writing is hidden, the writing was the cause. A book "
        "cover can lose score too, which is why a drop leads to a review (do the words agree with the product?) and not "
        "to removal. A ban on all text hits honest sellers, and the last two options strengthen the trick.",
        topic="eval-risks", level=4),
]
