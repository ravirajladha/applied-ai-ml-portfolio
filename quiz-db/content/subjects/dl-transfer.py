from helpers import mcq, tf, out, fill, lesson

SUBJECT = "dl-transfer"

TOPICS = [
    ("why-transfer", "Why pretrained features transfer"),
    ("extract-vs-finetune", "Feature extraction vs fine-tuning"),
    ("freezing", "Freezing layers: requires_grad, BatchNorm and the optimizer"),
    ("head", "Replacing the head and counting parameters"),
    ("lr", "Learning rates for fine-tuning"),
    ("forgetting", "Catastrophic forgetting"),
    ("augmentation", "Data augmentation for images"),
    ("small-data", "Small-data recipes and honest validation"),
    ("preprocessing", "Input preprocessing must match the pretrained model"),
    ("domain-shift", "Domain shift and negative transfer"),
    ("recipe", "A practical recipe and debugging order"),
]

LESSONS = {
    "why-transfer": lesson(
        "Training a deep network from scratch needs a huge labelled dataset. Transfer learning reuses a network "
        "someone already trained on one, so a few hundred of your own examples can be enough.",
        ["Pretraining means training a network on a large general dataset first. The weights it ends with become the starting point for your task.",
         "Early layers learn general patterns such as edges, colour blobs and simple textures, which are useful for almost any image task.",
         "Later layers combine those into parts and whole objects, and the last layer is tied to the exact classes of the original task.",
         "The reusable body of the network is called the backbone; the final task-specific part is called the head.",
         "Pretraining stands in for labelled data: its advantage is largest with little data and shrinks as your own labelled set grows very large."],
        example="""
image -> [edges] -> [textures] -> [parts] -> [objects]
         general -----------------------> task-specific
         reuse as is                      adapt or replace
""",
        lang="text",
        trap="Assuming a pretrained model only helps on the classes it was trained on. Its features describe "
             "images in general, so it helps on new classes too, as long as the new images resemble what it has seen."),
    "extract-vs-finetune": lesson(
        "There are two ways to use a pretrained network: keep it fixed and train only a new classifier, or keep "
        "training all of it. The right one depends on how much data you have and how close the task is.",
        ["Feature extraction: the backbone is frozen and only turns each input into a feature vector. A small new head is trained on those vectors.",
         "Fine-tuning: the pretrained weights themselves are trained further on the new data, usually with a small learning rate. Each step costs more, because every layer needs a gradient.",
         "Little data and a similar task: feature extraction, because moving the backbone has little to gain and a lot to overfit.",
         "Plenty of data, or a task that looks different from the pretraining data: fine-tune, because the features themselves need to change.",
         "A frozen backbone gives the same features for the same input every time, so they can be computed once and stored if inputs are not randomly augmented."],
        example="""
               similar task        different task
little data    frozen + new head   frozen, earlier features
lots of data   fine-tune, gently   fine-tune all layers
""",
        lang="text",
        trap="Fine-tuning every layer because it sounds more powerful. On a few hundred examples it often scores "
             "below the frozen backbone, because millions of weights are free to memorise the training set."),
    "freezing": lesson(
        "Freezing a layer means its weights stay exactly as they are while the rest of the network trains. "
        "In PyTorch that takes one flag, plus two details that are easy to miss.",
        ["`p.requires_grad = False` tells autograd not to compute a gradient for parameter `p`, so its `.grad` stays `None`.",
         "An optimizer skips any parameter whose `.grad` is `None`, so neither the learning rate, momentum nor weight decay can move a frozen weight.",
         "Passing only the trainable parameters to the optimizer makes the intent explicit and avoids surprises from gradients computed before the freeze.",
         "A frozen layer still runs in the forward pass, and gradients still flow through it to any trainable layer that comes before it.",
         "BatchNorm keeps running averages that update in train mode even when its weights are frozen. Putting that layer in eval mode stops them."],
        example="""
import torch.nn as nn
net = nn.Sequential(nn.Linear(6, 5), nn.Linear(5, 2))
net[0].requires_grad_(False)          # freeze layer 0
names = [n for n, p in net.named_parameters()
         if p.requires_grad]
print(names)        # ['1.weight', '1.bias']
""",
        trap="Thinking `requires_grad = False` freezes everything about a BatchNorm layer. Its running mean and "
             "variance are not parameters; they keep changing in train mode until that layer is switched to eval mode."),
    "head": lesson(
        "A pretrained network ends in a layer built for its original classes. To use it for your task you swap "
        "that last layer for one of the right size.",
        ["The head is the last layer (or last few layers) that turns the backbone's feature vector into the outputs of one task.",
         "The new head's input size must equal the size of the feature vector the backbone produces; its output size is your number of classes.",
         "A `Linear(a, b)` layer has `a * b` weights plus `b` biases, which is how you count what a new head adds.",
         "A newly created layer is trainable by default, so freeze the backbone first and attach the new head afterwards.",
         "Pretrained weights cannot be loaded into a layer of a different shape, so only the backbone's weights are loaded."],
        example="""
import torch.nn as nn
net = nn.Sequential(nn.Linear(20, 32), nn.ReLU(),
                    nn.Linear(32, 100))
feat = net[2].in_features            # read it, don't guess
net[2] = nn.Linear(feat, 6)          # 6 new classes
print(feat, sum(p.numel() for p in net[2].parameters()))
# 32 198
""",
        trap="Replacing the head and then freezing every parameter of the model. The new head is frozen too, "
             "nothing is left to train, and either the optimizer or `backward()` raises an error."),
    "lr": lesson(
        "Pretrained weights are already close to a good solution, so fine-tuning moves them in small steps. "
        "The new head starts from random values and needs bigger ones.",
        ["The learning rate sets how far each weight moves per step. Fine-tuning typically uses a rate 10 to 100 times smaller than training from scratch.",
         "A large rate on pretrained layers overwrites the features that made the model worth reusing.",
         "Parameter groups let one optimizer use a small rate for the backbone and a larger one for the new head.",
         "Layer-wise rates go further: the rate shrinks from the head down to the earliest layers, which hold the most general features.",
         "Gradual unfreezing trains the head first and then unfreezes the backbone from the top down. Warm-up raises the rate slowly over the first steps, while the new head is still producing noise."],
        example="""
layer     role               learning rate
head      new, random        1e-3   (largest)
block 3   task-specific      1e-4
block 2   mid-level          3e-5
block 1   edges, textures    1e-5   (smallest)
""",
        lang="text",
        trap="Copying the learning rate from a from-scratch recipe. A rate that suits random weights is far too "
             "large for pretrained ones: the loss jumps in the first steps and the result can end below the frozen baseline."),
    "forgetting": lesson(
        "A network trained on a new task can lose what it knew before, quickly and almost completely. This is "
        "catastrophic forgetting, and a fine-tune has to be set up to limit it.",
        ["Training only minimises the loss on the data it is shown. Nothing in that loss rewards keeping the old skill, so the weights drift away from it.",
         "Small learning rates and few epochs keep the weights near their pretrained values, which limits the damage.",
         "Frozen layers cannot forget: whatever stays frozen computes exactly what it computed before.",
         "Rehearsal (also called replay) mixes examples of the old task into the new training batches, so the loss keeps both skills in view.",
         "Forgetting is measured, not guessed: evaluate on held-out data of the old task before and after fine-tuning."],
        example="""
made-up accuracies, to show the pattern
                     old task   new task
before fine-tuning      90%        --
new data only           35%        88%     forgot
new + some old data     86%        87%     kept both
""",
        lang="text",
        trap="Checking only the new task's score after fine-tuning. Forgetting is invisible there; the old task's "
             "score has to be measured as well, on data kept aside for that purpose."),
    "augmentation": lesson(
        "Augmentation makes new training images out of the ones you have by flipping, cropping or recolouring "
        "them. It is the cheapest way to make a small image dataset go further.",
        ["Each epoch the network sees a slightly different random version of every training image, which makes memorising exact pixels much harder.",
         "Common choices are a horizontal flip, a random crop and colour jitter (small random changes of brightness, contrast and colour).",
         "An augmentation must be label-preserving: the changed image must still have the same correct answer.",
         "Whether the label survives depends on the task: a mirror image is fine for a cat, wrong for text or for a left-versus-right finding.",
         "Augmentation is applied to training data only. Validation and test images get one fixed preparation with nothing random in it."],
        example="""
import torch
img = torch.tensor([[7, 8],
                    [9, 0]])
print(torch.flip(img, [1]).tolist())   # [[8, 7], [0, 9]]
print(torch.flip(img, [0]).tolist())   # [[9, 0], [7, 8]]
""",
        trap="Switching on every augmentation a library offers. One that changes the meaning of the image (a "
             "rotated digit, a colour shift when colour is the label) feeds the model wrongly labelled data."),
    "small-data": lesson(
        "With a few hundred labelled examples, a large network can memorise them all. A handful of habits keep "
        "a fine-tune from overfitting and keep its reported score honest.",
        ["Fewer trainable weights means less room to memorise: a frozen backbone with a single linear head is the safest start.",
         "Early stopping keeps the checkpoint with the best validation score instead of the last one.",
         "Weight decay and stronger augmentation both make memorising harder without needing more data.",
         "A tiny validation set gives a noisy score: with 50 images, one image is worth 2 percentage points.",
         "Validation data must be truly separate: split before augmenting, keep related images (same patient, same video) on one side, and use the test set once."],
        example="""
train 99%   val 72%   -> overfitting

things to try:
  - freeze more layers, use a smaller head
  - stronger augmentation, weight decay
  - early stopping on the validation score
  - more labelled data, if it can be had
""",
        lang="text",
        trap="Tuning on the test set. Each time a choice is made by looking at test accuracy, the test set turns "
             "into a second validation set and its number stops being an honest estimate."),
    "preprocessing": lesson(
        "A pretrained network only works on inputs prepared the way its training inputs were. Get the "
        "preparation wrong and nothing crashes: the accuracy is just quietly bad.",
        ["Normalising an input means computing `(x - mean) / std`, usually per colour channel, after scaling pixels from 0-255 down to 0-1.",
         "Use the mean and standard deviation the model was pretrained with: its first layers were tuned to inputs on that scale.",
         "Channel order matters: a model trained on red-green-blue images sees wrong colours if it is fed blue-green-red, and no error is raised.",
         "Image size matters too: features were learned for objects at a certain size in pixels, so resize inputs to about the pretraining resolution.",
         "Text models have the same rule: use the tokenizer the model was trained with, because each token id selects a learned row of numbers."],
        example="""
import torch
pixel = torch.tensor([51.0, 153.0])   # stored as 0-255
x = pixel / 255                       # now 0.2 and 0.6
mean, std = 0.4, 0.1
print(((x - mean) / std).round().tolist())  # [-2.0, 2.0]
""",
        trap="Trusting that a wrong input would cause an error. A wrong mean, a missed division by 255 or swapped "
             "channels all have the right shape, so the model runs and simply predicts badly."),
    "domain-shift": lesson(
        "Transfer works because the new data resembles the old. When it does not, pretrained features help less "
        "and can even hurt. You should be able to spot that and know what to try.",
        ["Domain shift is a difference between the data a model was trained on and the data it now sees: photos versus X-rays, or photos versus spectrograms.",
         "The further the new domain is from the source, the less the later layers transfer; early edge and texture features travel furthest.",
         "Negative transfer means the pretrained start gives a worse result on the new task than training without it.",
         "To detect it, train the same model from random weights and compare both on the same validation set.",
         "Remedies: unfreeze more layers, use features from earlier layers, find a model pretrained on a closer domain, or pretrain on your own unlabelled data."],
        example="""
source: everyday photos
  food photos           very close  -> frozen works
  product photos        close
  satellite images      further     -> fine-tune more
  X-rays, spectrograms  far         -> compare with scratch
""",
        lang="text",
        trap="Mixing up negative transfer and forgetting. Forgetting is losing the old task; negative transfer is "
             "the pretrained start making the new task worse than no pretraining at all."),
    "recipe": lesson(
        "Fine-tuning has many knobs, and a fixed order of work saves days. Start with the simplest thing that "
        "can work, prove the pipeline is right, and only then give the model more freedom.",
        ["Step 1: a frozen backbone with a new head. It trains in minutes and gives a baseline number every later change must beat.",
         "A baseline at chance level (100 divided by the number of balanced classes, in percent) points to a bug in labels or preprocessing, not to a weak model.",
         "Step 2: check the training code can drive the loss to near zero on a handful of examples. If it cannot, something is broken.",
         "Step 3: unfreeze, top layers first, with a small learning rate, and compare against the baseline on the same validation set.",
         "If fine-tuning is worse than the baseline, suspect in turn: a learning rate that is too high, BatchNorm in train mode on small batches, an optimizer missing parameters."],
        example="""
frozen backbone + head  ->  baseline (say 81%)
        |
tiny-batch check        ->  loss near 0? if not: bug
        |
unfreeze, small lr      ->  beats 81%? keep : debug
""",
        lang="text",
        trap="Starting with full fine-tuning and a tuned schedule. When the result is poor there is no baseline "
             "to compare with, so a bug, a bad learning rate and a hard task all look the same."),
}

QUESTIONS = [
    # ------------------------------------------------------------ why-transfer
    mcq("A network has been trained on millions of everyday photos. What do its first few layers typically "
        "respond to?",
        ["Simple patterns such as edges, colours and textures",
         "Whole objects such as a dog's face or a car wheel",
         "The names of the classes it was trained to predict",
         "Random noise, because early layers hardly train"], 0,
        "Think of what can be seen through a window only a few pixels wide.",
        "Early layers look at tiny patches of the image, so they learn edges, colours and textures. Those "
        "patterns appear in almost every image, which is why these layers can be reused for other tasks.",
        topic="why-transfer", level=1,
        diagram="""
image -> [layer 1] -> [layer 2] -> ... -> [last layer]
          edges        textures            classes
          general  ---------------------->  specific
"""),
    tf("A network pretrained to recognise everyday objects can still be a useful starting point for a task "
       "whose classes (say, five kinds of Indian sweets) were never among its training classes.", True,
       "Which part of the network knows about classes, and which part knows about images?",
       "Only the last layer is tied to the original classes. The layers before it describe images in general "
       "(shapes, textures, parts), and that description is useful for new classes of similar-looking images.",
       topic="why-transfer", level=1),
    mcq("What is the reusable body of a pretrained network, everything except its final task-specific "
        "layer, usually called?",
        ["The backbone", "The head", "The kernel", "The optimizer"], 0,
        "It is named after the part that holds the rest of a body up.",
         "The backbone turns an input into a feature vector. The head, which sits on top of it, turns that "
         "vector into the outputs of one task. Transfer learning keeps the backbone and replaces the head.",
         topic="why-transfer", level=1,
         analogy="A phone's hardware and operating system are the backbone; the app you install for one job is the head."),
    mcq("A network pretrained on 1,000 object classes is reused to tell apart 8 breeds of cattle from photos. "
        "Which part of it is the LEAST reusable?",
        ["The final layer that outputs the 1,000 class scores",
         "The first layer that detects edges and colour patches",
         "The middle layers that detect textures and body parts",
         "The pooling step that averages each feature map"], 0,
        "Which part was shaped by the exact list of original classes?",
        "The final layer has one output per original class, so it says nothing about cattle breeds and is "
        "replaced. Edges, fur textures and body parts are just as useful for cattle as for the original classes.",
        topic="why-transfer", level=2,
        diagram="""
photo -> [edges] -> [textures, parts] -> [1,000 scores]
         \\_________ backbone _________/      old head
"""),
    out("import torch, torch.nn as nn\n"
        "old = nn.Sequential(nn.Linear(4, 3), nn.ReLU(), nn.Linear(3, 10))\n"
        "new = nn.Sequential(nn.Linear(4, 3), nn.ReLU(), nn.Linear(3, 2))\n"
        "new[0].load_state_dict(old[0].state_dict())\n"
        "print(torch.equal(new[0].weight, old[0].weight))\n"
        "print(new[2].weight.shape == old[2].weight.shape)",
        ["True\nFalse", "True\nTrue", "False\nFalse", "False\nTrue"], 0,
        "Layer 0 was copied across. Compare the sizes of the two last layers.",
        "Transfer in miniature: the first layer's weights are copied from the old model, so they are equal. "
        "The last layers differ in size (10 outputs against 2), so the new one cannot be copied and starts fresh.",
        topic="why-transfer", level=2),
    mcq("On 500 labelled images, starting from pretrained weights beats training the same network from random "
        "weights by 25 points. On 2 million labelled images of the same task the gap almost disappears. Why?",
        ["With enough labels the network can learn good features on its own",
         "Pretrained weights stop working once the dataset is very large",
         "Large datasets need a larger learning rate, and that erases the gap",
         "Random weights always win once training runs for long enough"], 0,
        "What is pretraining a substitute for?",
        "Pretraining supplies features that would otherwise have to be learned from your own labels. With "
        "very many labels the network learns comparable features itself, so the head start matters less "
        "(it still tends to train faster).",
        topic="why-transfer", level=3),
    mcq("A backbone was pretrained to classify photos into object classes. You now need to predict one number "
        "from a photo: the weight of a mango in grams. Can the backbone be reused?",
        ["Yes: keep the backbone and attach a head with one output",
         "No: a classification backbone can only feed a classifier",
         "Yes, but only if the weights are first rounded into classes",
         "No: regression needs a network trained without any labels"], 0,
        "The backbone outputs a feature vector. What decides the kind of output?",
        "The backbone only produces features. The head and the loss define the task, so a one-output head "
        "trained with a regression loss (such as mean squared error) reuses the same features.",
        topic="why-transfer", level=3,
        analogy="The same eyes serve for naming a fruit and for judging its weight; only the final judgement differs."),
    mcq("A backbone pretrained on everyday photos has 10 blocks. For a distant task (grading woven fabric by its "
        "texture) a linear classifier is trained on the frozen output of each block. Block 6 scores best, above "
        "block 10. What is the most reasonable explanation?",
        ["Late blocks are tied to the source classes; middle ones stay general",
         "Late blocks have fewer weights, so they carry less information",
         "A linear classifier cannot be trained on the output of a last block",
         "Middle blocks were trained for longer than late blocks in pretraining"], 0,
        "What changes about a feature as you go deeper into a network trained for one set of classes?",
        "Depth trades generality for specificity. The last blocks encode what separates the source classes, "
        "which a distant task may not need, while middle blocks still hold general texture and pattern "
        "features. For far-away tasks, features from an earlier block can beat the final ones.",
        topic="why-transfer", level=4,
        diagram="""
block:    1   2   3   4   5   6   7   8   9   10
probe:    .   .   o   o   O   O   o   o   .   .
          too simple      best      too specific
"""),
    # ------------------------------------------------------------ extract-vs-finetune
    mcq("What is \"feature extraction\" with a pretrained network?",
        ["The backbone stays fixed and only a new classifier on top is trained",
         "The backbone is trained further on the new data with a small learning rate",
         "The most useful input columns are selected before any training starts",
         "The backbone is trained from random weights on the new data alone"], 0,
        "The network is used as a fixed tool that turns an image into numbers.",
        "In feature extraction the pretrained backbone is frozen. It converts each input into a feature "
        "vector, and the only thing trained is a small new classifier (the head) on those vectors.",
        topic="extract-vs-finetune", level=1,
        diagram="""
image -> [ pretrained backbone ] -> features -> [ new head ]
              frozen (fixed)                     trained
"""),
    tf("Fine-tuning lets more weights change than feature extraction does, so it gives the better model "
       "however few labelled examples there are.", False,
       "Extra freedom has to be paid for with data.",
       "With a few hundred examples, millions of free weights can memorise the training set, and full "
       "fine-tuning often scores below a frozen backbone with a new head. Fine-tuning pays off when "
       "there is enough data, or when the features really have to change.",
       topic="extract-vs-finetune", level=1),
    mcq("What is \"fine-tuning\" a pretrained network?",
        ["Training its pretrained weights further on the new task's data",
         "Training a new network of the same shape from random weights",
         "Searching for the best batch size and number of epochs",
         "Using the pretrained network as it is, with no training at all"], 0,
        "The pretrained weights are the starting point, not the end point.",
        "Fine-tuning continues training from the pretrained weights on your data, usually gently, so the "
        "features adapt to the new task instead of being learned from nothing.",
        topic="extract-vs-finetune", level=1,
        analogy="A trained cook joining a new restaurant adjusts known skills to the new menu; nobody sends them back to learn chopping."),
    fill("A frozen backbone is used on 500 training images for 20 epochs, with no random augmentation. If each "
         "image's features are computed once and saved to disk, the backbone processes ____ images in total "
         "instead of 10,000.", "500",
         "A frozen network gives the same output for the same image every time.",
         "The backbone never changes, so an image's features never change. Compute them once (500 forward "
         "passes), store them, and train the head on the stored vectors for all 20 epochs.",
         topic="extract-vs-finetune", level=2,
         analogy="Caching the result of a pure function: the same input always gives the same output, so it is computed once."),
    out("import torch, torch.nn as nn\n"
        "backbone = nn.Sequential(nn.Linear(8, 4), nn.ReLU())\n"
        "images = torch.ones(5, 8)\n"
        "with torch.no_grad():\n"
        "    feats = backbone(images)\n"
        "print(feats.shape, feats.requires_grad)",
        ["torch.Size([5, 4]) False", "torch.Size([5, 4]) True",
         "torch.Size([5, 8]) False", "torch.Size([4, 5]) True"], 0,
        "5 inputs go in. How many numbers per input come out, and is a graph recorded?",
        "Each of the 5 inputs becomes a vector of 4 features, so the shape is (5, 4). Inside "
        "`torch.no_grad()` no graph is built, so the features are plain data: exactly what a feature "
        "extractor should hand to the head.",
        topic="extract-vs-finetune", level=2),
    mcq("With the same model and batch size, why does a training step of full fine-tuning cost more time and "
        "memory than a step with a frozen backbone?",
        ["Gradients are computed for every layer, not only for the head",
         "The forward pass through the backbone is skipped when it is frozen",
         "A frozen backbone is automatically stored in half precision",
         "Fine-tuning has to process every batch twice, once per mode"], 0,
        "What does the backward pass need from each layer it visits?",
        "Both run the forward pass. Fine-tuning also runs backward through every layer, which needs the "
        "stored activations of each one. With a frozen backbone, backward stops at the head.",
        topic="extract-vs-finetune", level=2),
    mcq("You have 80,000 labelled microscope images of cells and a backbone pretrained on everyday photos. "
        "A frozen backbone with a linear head, trained until its loss stopped falling, reaches 74% on "
        "validation and about 74% on the training set too. "
        "What is the sensible next step?",
        ["Fine-tune all layers with a small learning rate",
         "Keep the backbone frozen and train the head longer",
         "Freeze the head and stop, since 74% is the ceiling",
         "Cut the training set down to avoid overfitting"], 0,
        "Training and validation scores are equal and low. Is the model overfitting or underfitting?",
        "Equal, low scores mean underfitting: photo features do not describe cells well enough, and a "
        "linear head cannot fix that. With 80,000 labels there is enough data to adapt the features "
        "themselves, so unfreeze and fine-tune.",
        topic="extract-vs-finetune", level=3,
        diagram="""
               similar task       different task
little data    frozen + head      hard case
lots of data   fine-tune gently   fine-tune all   <- here
"""),
    mcq("To save time, a developer caches the frozen backbone's features for each training image once and "
        "trains the head on the cache. Later they add random crops and flips to the image pipeline, but "
        "validation accuracy does not change at all. Why?",
        ["The head still trains on the cached features of the original images",
         "Random crops and flips have no effect at all when the backbone is frozen",
         "Augmentation only starts to help after the head has converged",
         "The cache stores the augmented images, so each one is seen twice"], 0,
        "Where do the features the head sees come from now?",
        "The cache was computed from one fixed version of each image. The augmented images never reach "
        "the head. To use random augmentation, the backbone must run on the fresh image every step "
        "(or several augmented versions must be cached).",
        topic="extract-vs-finetune", level=3),
    mcq("You have 400 labelled close-up images of circuit-board defects, which look nothing like everyday "
        "photos, and a backbone pretrained on everyday photos. Last-layer features with a linear head give 71% validation accuracy. Fine-tuning all layers "
        "gives 99% training and 68% validation accuracy. Which next step is the most promising?",
        ["Train a small classifier on the frozen features of a middle block",
         "Fine-tune all layers once more with a ten times larger learning rate",
         "Train the same network from random weights on the 400 images",
         "Fine-tune all layers for three times as many epochs as before"], 0,
        "Two facts matter: how few images there are, and how unlike everyday photos they are.",
        "Full fine-tuning has already overfitted 400 images, and more of it (larger rate, more epochs, or "
        "from scratch) overfits more. The last layers are specialised to photo classes; middle-block "
        "features are more general and can be used without training any backbone weight.",
        topic="extract-vs-finetune", level=4),
    # ------------------------------------------------------------ freezing
    out("import torch.nn as nn\n"
        "net = nn.Sequential(nn.Linear(4, 3), nn.ReLU(), nn.Linear(3, 2))\n"
        "for p in net[0].parameters():\n"
        "    p.requires_grad = False\n"
        "print([p.requires_grad for p in net.parameters()])",
        ["[False, False, True, True]", "[False, True, True, True]",
         "[False, True, False, True]", "[False, False, False, False]"], 0,
        "Each Linear layer has two parameter tensors: a weight and a bias. ReLU has none.",
        "The parameters come in order: layer 0's weight and bias, then layer 2's weight and bias. The loop "
        "freezes both tensors of layer 0 and leaves layer 2 trainable.",
        topic="freezing", level=1),
    mcq("You have 300 labelled images and a large pretrained backbone. What is the main reason to freeze the "
        "backbone while the new head trains?",
        ["So that 300 images cannot overwrite the features it already has",
         "So that the backbone is left out of the forward pass altogether",
         "So that the head is forced to start from the pretrained weights",
         "So that the backbone's weights can be stored in fewer bytes"], 0,
        "What could a few hundred examples do to millions of weights if they were free to move?",
        "Frozen weights cannot change, so a small dataset cannot damage (or memorise with) the pretrained "
        "features. Only the head's few weights are fitted, and each step is also cheaper.",
        topic="freezing", level=1,
        analogy="Marking a well-tested library as read-only while you write new code on top of it: your bugs cannot break what already works.",
        diagram="""
image -> [block 1][block 2][block 3] -> [head] -> classes
          frozen   frozen   frozen      trains
"""),
    tf("A frozen layer still takes part in the forward pass: it computes its output as usual and passes it "
       "on to the next layer.", True,
       "Freezing is about updates, not about use.",
       "Freezing only stops a layer's weights from being updated. The layer still transforms its input in "
       "every forward pass; otherwise the head would have nothing to work with.",
       topic="freezing", level=2,
       diagram="""
forward :  x --> [frozen layer] --> [head] --> loss
update  :         (no change)       (changes)
"""),
    out("import torch, torch.nn as nn\n"
        "net = nn.Sequential(nn.Linear(4, 3), nn.ReLU(), nn.Linear(3, 2))\n"
        "for p in net[0].parameters():\n"
        "    p.requires_grad = False\n"
        "net(torch.ones(1, 4)).sum().backward()\n"
        "print(net[0].weight.grad is None, net[2].weight.grad is None)",
        ["True False", "False False", "False True", "True True"], 0,
        "backward() fills .grad only for parameters that asked for a gradient.",
        "Layer 0 is frozen, so autograd computes nothing for it and its `.grad` stays `None`. Layer 2 is "
        "trainable and receives a gradient tensor.",
        topic="freezing", level=2),
    fill("Complete the line so that the optimizer receives only the parameters that are not frozen:\n"
         "torch.optim.SGD([p for p in model.parameters() if p.____], lr=0.01)", "requires_grad",
         "It is the same flag that was set to False to freeze a parameter.",
         "`p.requires_grad` is True for trainable parameters and False for frozen ones. Filtering on it hands "
         "the optimizer exactly the weights that are meant to move, which makes the intent visible in the code.",
         topic="freezing", level=2),
    out("import torch, torch.nn as nn\n"
        "net = nn.Sequential(nn.Linear(4, 3), nn.Linear(3, 2))\n"
        "net[0].weight.requires_grad = False\n"
        "before = net[0].weight.clone()\n"
        "opt = torch.optim.SGD(net.parameters(), lr=0.1,\n"
        "                      momentum=0.9, weight_decay=0.5)\n"
        "for _ in range(3):\n"
        "    opt.zero_grad()\n"
        "    net(torch.ones(2, 4)).sum().backward()\n"
        "    opt.step()\n"
        "print(torch.equal(net[0].weight, before))",
        ["True", "False", "RuntimeError", "ValueError"], 0,
        "What does the optimizer do with a parameter whose .grad is None?",
        "The frozen weight was handed to the optimizer, but it never gets a gradient, and the optimizer "
        "skips any parameter whose `.grad` is `None` entirely. Weight decay and momentum are part of the "
        "update that is skipped, so they cannot move it either. Nothing fails, and nothing changes.",
        topic="freezing", level=3),
    out("import torch, torch.nn as nn\n"
        "bn = nn.BatchNorm1d(2)\n"
        "for p in bn.parameters():\n"
        "    p.requires_grad = False\n"
        "start = bn.running_mean.clone()\n"
        "x = torch.tensor([[2.0, 4.0], [4.0, 8.0]])\n"
        "bn.train()\n"
        "bn(x)\n"
        "mid = bn.running_mean.clone()\n"
        "bn.eval()\n"
        "bn(x)\n"
        "print(torch.equal(mid, start), torch.equal(bn.running_mean, mid))",
        ["False True", "True True", "False False", "True False"], 0,
        "The running mean is not a parameter. What decides whether it is updated?",
        "`requires_grad = False` freezes only the layer's learnable scale and shift. The running mean and "
        "variance are buffers updated by every forward pass in train mode, so the first check is False. "
        "In eval mode they are left alone, so the second is True. A frozen BatchNorm layer also needs eval mode.",
        topic="freezing", level=3),
    out("import torch, torch.nn as nn\n"
        "layer = nn.Linear(2, 1)\n"
        "opt = torch.optim.SGD(layer.parameters(), lr=0.1)\n"
        "layer(torch.ones(1, 2)).sum().backward()\n"
        "layer.weight.requires_grad = False     # frozen too late\n"
        "before = layer.weight.clone()\n"
        "opt.step()\n"
        "print(torch.equal(layer.weight, before))\n"
        "opt.zero_grad()\n"
        "before = layer.weight.clone()\n"
        "opt.step()\n"
        "print(torch.equal(layer.weight, before))",
        ["False\nTrue", "True\nTrue", "False\nFalse", "True\nFalse"], 0,
        "The optimizer never looks at requires_grad. It looks at what is stored in .grad.",
        "The gradient was computed before the freeze and is still stored in `.grad`, so the first step "
        "moves the \"frozen\" weight. `zero_grad()` then resets `.grad` to `None`, and from there on the "
        "weight is skipped. Freeze before the first backward pass, or give the optimizer only trainable "
        "parameters.",
        topic="freezing", level=4),
    mcq("A network has six blocks. Plan A freezes blocks 1 to 3 and trains blocks 4 to 6. Plan B freezes "
        "blocks 4 to 6 and trains blocks 1 to 3. Which plan saves more work in the backward pass, and why?",
        ["Plan A: backward can stop once it reaches the first trainable block",
         "Plan B: frozen blocks near the output block all gradients behind them",
         "Both the same: three blocks are frozen in each of the two plans",
         "Neither: freezing changes the update step, never the backward pass"], 0,
        "To reach block 1's weights, what must the gradient pass through?",
        "Gradients flow from the loss backwards. In plan A nothing before block 4 needs a gradient, so "
        "backward stops there. In plan B the gradient must still travel through frozen blocks 6, 5 and 4 "
        "to reach the trainable ones; only the weight gradients of the frozen blocks are skipped.",
        topic="freezing", level=4,
        diagram="""
plan A  [1][2][3] [4][5][6] -> loss    backward: 6,5,4 stop
         frozen     train
plan B  [1][2][3] [4][5][6] -> loss    backward: 6,5,4,3,2,1
          train     frozen
"""),
    # ------------------------------------------------------------ head
    mcq("In a classifier built on a pretrained network, what is the \"head\"?",
        ["The last layer or layers that turn features into task outputs",
         "The first layer, which receives the raw pixels of the image",
         "The part of the code that loads and resizes the input images",
         "The largest block of the network, measured by its weight count"], 0,
        "It sits on top of the backbone and gives the final answer.",
        "The backbone produces a feature vector; the head turns that vector into what the task needs, for "
        "example one score per class. A new task gets a new head.",
        topic="head", level=1,
        analogy="A drill body with exchangeable bits: the motor (backbone) stays, the bit (head) is chosen for the job."),
    out("import torch, torch.nn as nn\n"
        "model = nn.Sequential(nn.Linear(8, 16), nn.ReLU(), nn.Linear(16, 10))\n"
        "model[2] = nn.Linear(16, 3)\n"
        "print(model(torch.ones(5, 8)).shape)",
        ["torch.Size([5, 3])", "torch.Size([5, 10])", "torch.Size([3, 5])", "torch.Size([5, 16])"], 0,
        "The last layer was swapped. How many outputs does the new one have per input?",
        "The old last layer gave 10 scores per input. It is replaced by one that takes the same 16 features "
        "and gives 3 scores, so 5 inputs produce a (5, 3) output.",
        topic="head", level=1),
    tf("When a pretrained 1,000-class network is reused for a 4-class task, the new final layer must also "
       "have 1,000 outputs so that it matches the backbone.", False,
       "The final layer has one output per class of which task?",
       "The head must match the backbone on its input side only (the feature size). Its number of outputs "
       "is the number of classes in the new task, here 4.",
       topic="head", level=1,
       diagram="""
old:  [backbone] -> features -> [old head] -> 1,000 scores
new:  [backbone] -> features -> [new head] -> 4 scores
"""),
    fill("A backbone produces a vector of 128 features per image. A new head `nn.Linear(128, 5)` adds ____ "
         "trainable parameters (weights plus biases).", "645",
         "One weight for every input-output pair, and one bias per output.",
         "128 * 5 = 640 weights and 5 biases, 645 in total. Next to a backbone with millions of "
         "weights this is tiny, which is why training only the head suits small datasets.",
         topic="head", level=2),
    out("import torch.nn as nn\n"
        "model = nn.Sequential(nn.Linear(8, 16), nn.ReLU(), nn.Linear(16, 10))\n"
        "for p in model.parameters():\n"
        "    p.requires_grad = False\n"
        "model[2] = nn.Linear(16, 3)\n"
        "train = sum(p.numel() for p in model.parameters() if p.requires_grad)\n"
        "total = sum(p.numel() for p in model.parameters())\n"
        "print(train, total)",
        ["51 195", "0 195", "51 365", "195 195"], 0,
        "Everything was frozen first; the last layer was created afterwards. Is a new layer frozen?",
        "A freshly created layer is trainable by default, so only the new head counts as trainable: "
        "16 * 3 + 3 = 51. The total is the frozen first layer (8 * 16 + 16 = 144) plus the head: 195. "
        "The old 10-output layer is gone and is not counted.",
        topic="head", level=2),
    mcq("This line swaps the head of a pretrained image model whose last layer is called `fc`. What is "
        "gained by reading `model.fc.in_features` instead of typing a number?",
        ["It makes the new head fit whatever feature size the backbone outputs",
         "It copies the old head's trained weights into the new four-class head",
         "It freezes the new head so that only the backbone is trained",
         "It makes the backbone resize its features to four numbers per image"], 0,
        "The new layer's input side has to line up with what comes out of the backbone.",
        "`in_features` is the size of the feature vector the old head received. Reading it from the model "
        "instead of typing a number keeps the new head correct for any backbone; a wrong number fails with "
        "a shape error on the first forward pass.",
        code="model.fc = nn.Linear(model.fc.in_features, 4)",
        lang="text", topic="head", level=2),
    out("import torch, torch.nn as nn\n"
        "model = nn.Sequential(nn.Linear(8, 16), nn.ReLU(), nn.Linear(16, 10))\n"
        "model[2] = nn.Linear(16, 3)\n"
        "for p in model.parameters():\n"
        "    p.requires_grad = False\n"
        "params = [p for p in model.parameters() if p.requires_grad]\n"
        "print(len(params))\n"
        "opt = torch.optim.SGD(params, lr=0.1)",
        ["0\nValueError", "2\nValueError", "0", "2"], 0,
        "The freezing loop runs after the head was swapped. What does it reach?",
        "The head was attached first, so the loop over all parameters freezes it as well. No parameter is "
        "left to train, the list is empty, and an optimizer refuses an empty parameter list with a "
        "ValueError. Freeze the backbone first, or freeze only the backbone's parameters.",
        topic="head", level=3),
    mcq("A convolutional backbone outputs a feature map of 512 channels, each 7 x 7, per image. Head A "
        "averages each channel to one number and applies `Linear(512, 3)`. Head B flattens the whole map "
        "and applies `Linear(25088, 3)`. For a dataset of 200 images, which statement is right?",
        ["A has 1,539 weights, B has 75,267: A is far less likely to overfit",
         "A has 1,539 weights, B has 75,267: B is far less likely to overfit",
         "A and B have equal weight counts, so the choice does not matter",
         "A cannot work, because averaging removes all of the information"], 0,
        "512 * 7 * 7 = 25,088. Count weights plus biases for each head.",
        "A: 512 * 3 + 3 = 1,539. B: 25,088 * 3 + 3 = 75,267, about 49 times more, for the same 200 images. "
        "Averaging each channel (global average pooling) keeps what was detected and drops where, which is "
        "usually enough for classification and leaves much less to memorise.",
        topic="head", level=3,
        diagram="""
features: 512 x 7 x 7
  A: average each channel -> 512    -> Linear(512, 3)
  B: flatten everything   -> 25088  -> Linear(25088, 3)
"""),
    out("import torch.nn as nn\n"
        "old = nn.Sequential(nn.Linear(8, 16), nn.ReLU(), nn.Linear(16, 10))\n"
        "new = nn.Sequential(nn.Linear(8, 16), nn.ReLU(), nn.Linear(16, 3))\n"
        "state = old.state_dict()\n"
        "new.load_state_dict(state, strict=False)\n"
        "print(\"loaded\")",
        ["RuntimeError", "loaded", "KeyError", "ValueError"], 0,
        "strict=False forgives names that are missing or extra. Is that the problem here?",
        "The names in the two models match; what differs is the shape of the last layer (10 x 16 against "
        "3 x 16). `strict=False` only ignores missing or unexpected names, so the size mismatch still "
        "raises RuntimeError. Remove the head's entries from the state dict before loading.",
        topic="head", level=4),
    # ------------------------------------------------------------ lr
    out("w = 1.0\n"
        "grad = 2.0\n"
        "for lr in (0.1, 0.001):\n"
        "    print(round(w - lr * grad, 3))",
        ["0.8\n0.998", "0.9\n0.999", "0.8\n0.98", "1.2\n1.002"], 0,
        "One update is: new weight = weight - learning rate * gradient.",
        "With lr = 0.1 the weight moves by 0.2, to 0.8. With lr = 0.001 it moves by 0.002, to 0.998. "
        "The same gradient changes a weight 100 times less at the smaller rate, which is how fine-tuning "
        "keeps pretrained weights close to where they started.",
        topic="lr", level=1),
    mcq("Why is the learning rate for fine-tuning a pretrained backbone usually much smaller than the one "
        "used to train the same network from random weights?",
        ["The weights are already good; big steps would wreck them",
         "Pretrained weights are stored with less numerical precision",
         "A small rate makes each training step run much faster",
         "Big steps are only allowed while the weights are frozen"], 0,
        "Random weights have far to travel. Pretrained weights do not.",
        "A pretrained backbone already sits near a good solution. It needs small adjustments; large steps "
        "throw away the learned features. Random weights are far from any solution and need large steps.",
        topic="lr", level=1,
        analogy="A sitar that is almost in tune needs a slight turn of the peg; a big twist puts it further out than before."),
    mcq("A model is made of a pretrained backbone and a brand-new, randomly initialised head. When the two "
        "parts are given different learning rates, which part gets the larger one?",
        ["The head, because it starts from random values",
         "The backbone, because it has far more weights",
         "The backbone, because its features matter most",
         "Neither: one model can have only one learning rate"], 0,
        "Which part still has everything to learn?",
         "The head starts from random values and must move a long way, so it can take a larger rate. The "
         "backbone is already useful and should only be nudged.",
         topic="lr", level=1),
    out("import torch\n"
        "body = torch.nn.Parameter(torch.tensor(1.0))\n"
        "head = torch.nn.Parameter(torch.tensor(1.0))\n"
        "opt = torch.optim.SGD([{\"params\": [body], \"lr\": 0.01},\n"
        "                       {\"params\": [head]}], lr=0.1)\n"
        "(body + head).backward()\n"
        "opt.step()\n"
        "print(round(body.item(), 2), round(head.item(), 2))",
        ["0.99 0.9", "0.9 0.9", "0.9 0.99", "0.99 0.99"], 0,
        "Both gradients are 1. The second group names no rate of its own.",
        "Each dictionary is a parameter group. The first sets its own rate, 0.01; the second falls back to "
        "the optimizer's default, 0.1. With a gradient of 1 for both, `body` moves to 0.99 and `head` to 0.9: "
        "one optimizer, two speeds.",
        topic="lr", level=2),
    tf("In gradual unfreezing, the layers nearest the output are trained first, and layers nearer the "
       "input are unfrozen later.", True,
       "Which layers are the most task-specific, and so need to change the most?",
       "The head and the top layers are the most task-specific, so they are adapted first. Earlier layers "
       "hold general features and are unfrozen last (or never), once the layers above them have settled.",
       topic="lr", level=2,
       diagram="""
stage 1   [b1][b2][b3][head]     train: head
stage 2   [b1][b2][b3][head]     train: b3, head
stage 3   [b1][b2][b3][head]     train: b2, b3, head
"""),
    mcq("A random new head is attached to a pretrained backbone and all layers train from step one. Why does "
        "a learning-rate warm-up (starting near zero and rising over the first steps) help here?",
        ["A random head's first gradients are large and could upset the backbone",
         "The backbone's weights have to be re-initialised during the first steps",
         "Warm-up lets the optimizer skip the frozen layers for the first steps",
         "The data loader needs the first steps to finish shuffling the images"], 0,
        "What flows back into the backbone while the head is still producing nonsense?",
        "At the start the head's outputs are random, so the loss is high and the gradients sent back into "
        "the backbone are large and uninformative. Tiny steps at first let the head settle before the "
        "backbone is moved in earnest.",
        topic="lr", level=2),
    out("top_lr, decay = 0.01, 0.5\n"
        "layers = [\"block1\", \"block2\", \"block3\", \"head\"]\n"
        "for depth, name in enumerate(reversed(layers)):\n"
        "    print(name, top_lr * decay ** depth)",
        ["head 0.01\nblock3 0.005\nblock2 0.0025\nblock1 0.00125",
         "block1 0.01\nblock2 0.005\nblock3 0.0025\nhead 0.00125",
         "head 0.01\nblock3 0.005\nblock2 0.005\nblock1 0.005",
         "head 0.01\nblock3 0.0025\nblock2 0.000625\nblock1 0.00015625"], 0,
        "The list is walked from the head backwards, and each step multiplies by the decay once more.",
        "Layer-wise learning-rate decay: the head gets the top rate and each layer below it gets half the "
        "rate of the one above: 0.01, 0.005, 0.0025, 0.00125. The earliest, most general layers move least.",
        topic="lr", level=3),
    mcq("A pretrained backbone with a new random head for 10 balanced classes is trained with plain SGD and "
        "one learning rate, 0.00001, for every layer. The inputs and labels have been checked. After five "
        "epochs the training loss has moved only from 2.30 to 2.21. What is the best fix?",
        ["Give the head its own, much larger learning rate",
         "Lower the single learning rate by another ten times",
         "Freeze the head and train only the backbone layers",
         "Normalise the inputs with the dataset's own statistics"], 0,
        "The loss is still about where a model that guesses among 10 classes would be. Which weights have furthest to go?",
        "A rate small enough to protect the backbone is too small for a head that starts from random "
        "values, so the loss barely leaves chance level. Put the head in its own parameter group with a "
        "larger rate (or train the head alone first).",
        topic="lr", level=3),
    mcq("One optimizer is built with every parameter of the model. Stage 1 freezes the backbone and trains "
        "the head for 10 epochs, with a schedule that brings the learning rate down to zero by the end of "
        "epoch 10 and holds it there. Stage 2 unfreezes the backbone and trains 10 more epochs with the same "
        "optimizer and scheduler. The backbone now gets gradients, yet no weight changes. What is the cause?",
        ["The schedule has ended, so the learning rate is now zero",
         "Unfrozen layers need one epoch before gradients are applied",
         "A weight that was frozen at first is skipped by the optimizer for good",
         "The head has converged, so no gradient reaches the backbone"], 0,
        "Gradients exist. What else decides the size of an update?",
        "An update is the learning rate times the gradient. The schedule was planned for stage 1 and has "
        "already brought the rate to zero, so stage 2 multiplies real gradients by nothing. (The optimizer "
        "does not remember that a weight was once frozen; it only looks at `.grad`.) Print the rate, and "
        "start stage 2 with its own small rate and its own schedule.",
        topic="lr", level=4,
        diagram="""
lr |\\
   | \\
   |  \\__________________
   +---------+------------> epoch
     stage 1    stage 2 (lr ~ 0)
"""),
    # ------------------------------------------------------------ forgetting
    mcq("A model that recognises 50 grocery items is trained further on images of 5 new items only. "
        "Afterwards it is poor at the original 50. Why does training on new data alone erase an old skill?",
        ["The loss only measures the new data, so nothing holds the old skill in place",
         "The network runs out of weights, so old items are deleted to make room",
         "Old skills fade with time, whether or not any training is taking place",
         "The optimizer resets every weight to random before each new dataset"], 0,
        "What is the training loss computed on, and what does it not see?",
        "Gradient descent changes the weights in whatever way lowers the loss on the data shown. The old "
        "items are not in that data, so changes that ruin them cost nothing. This is catastrophic forgetting.",
        topic="forgetting", level=1,
        analogy="Someone who moves abroad and speaks only the new language for years: nothing in daily life rewards keeping the old one."),
    tf("Fine-tuning with a very small learning rate keeps the weights closer to their pretrained values than "
       "the same number of steps with a large learning rate.", True,
       "Each step moves a weight by the learning rate times the gradient.",
       "Smaller steps mean less total movement away from the starting point. Since the pretrained weights "
       "hold the old knowledge, staying near them is one simple way to forget less.",
       topic="forgetting", level=1),
    fill("To reduce forgetting, each training batch of 32 images is built so that 25% of it comes from the old "
         "task's data and the rest from the new task. Each batch then holds ____ old-task images.", "8",
         "A quarter of the batch.",
         "25% of 32 is 8 old images and 24 new ones. Mixing old examples into training is called rehearsal "
         "or replay: the loss now also rises when the old task gets worse, so the weights are held to both.",
         topic="forgetting", level=2,
         analogy="Revising a few old chapters every day while studying a new one, so the old ones are still there on the day they are needed."),
    mcq("A classifier for 50 products is fine-tuned on 5 new products using only the new products' images, "
        "and its accuracy on the old 50 collapses. The old training images are still available. What is the "
        "simplest effective fix?",
        ["Fine-tune on a mix of old and new product images",
         "Fine-tune on the new images for many more epochs",
         "Fine-tune on the new images at a higher learning rate",
         "Fine-tune on the new images with a larger batch size"], 0,
        "The loss can only protect what it can see.",
        "When old examples are part of every epoch, damaging the old classes raises the loss, so the "
        "optimizer has to find weights that serve all 55 products. More epochs or a higher rate on new "
        "data alone only pushes the weights further from the old skill.",
        topic="forgetting", level=2,
        diagram="""
new only :  [ n n n n n n n n ]   loss sees 5 products
mixed    :  [ o o o n o n o o ]   loss sees all 55
            o = old product image, n = new product image
"""),
    out("import torch, torch.nn as nn\n"
        "body = nn.Linear(4, 3).requires_grad_(False)\n"
        "old_head, new_head = nn.Linear(3, 5), nn.Linear(3, 2)\n"
        "x = torch.ones(2, 4)\n"
        "before = old_head(body(x))\n"
        "opt = torch.optim.SGD(new_head.parameters(), lr=0.1)\n"
        "for _ in range(5):\n"
        "    opt.zero_grad()\n"
        "    new_head(body(x)).sum().backward()\n"
        "    opt.step()\n"
        "print(torch.equal(old_head(body(x)), before))",
        ["True", "False", "RuntimeError", "None"], 0,
        "Which tensors does the optimizer hold, and which does the old task's output depend on?",
        "Only the new head is trained. The old task's output depends on the frozen body and the old head, "
        "and neither changed, so it is bit-for-bit the same. Keeping the old head on a frozen backbone "
        "adds a task with zero forgetting.",
        topic="forgetting", level=3,
        diagram="""
                    +-> [old head] -> old task (unchanged)
x -> [frozen body] -+
                    +-> [new head] -> new task (trained)
"""),
    mcq("A team fine-tunes a pretrained backbone on 300 images and will never need the original task again. "
        "Why should they still care if fine-tuning overwrites the pretrained features?",
        ["Those general features are what let the model generalise from 300 images",
         "The original task's classes are still needed to compute the new loss",
         "Overwritten features make every training step slower on the new data",
         "The pretrained features are needed to turn the dropout layers back on"], 0,
        "What made a 300-image dataset workable in the first place?",
        "The value of the pretrained model is its general features, learned from far more data than 300 "
        "images can offer. If aggressive fine-tuning replaces them with features fitted to those 300 "
        "images, validation accuracy on the new task itself drops.",
        topic="forgetting", level=3),
    mcq("To limit forgetting during fine-tuning, an engineer raises weight decay sharply. The old task gets "
        "worse, not better. Which change to the penalty targets forgetting directly?",
        ["Penalise each weight's distance from its pretrained value",
         "Penalise each weight's distance from zero more strongly",
         "Penalise only the weights of the new head's last layer",
         "Penalise the gradient's size instead of the weight's size"], 0,
        "Where does ordinary weight decay pull a weight, and where is the old knowledge stored?",
        "Ordinary weight decay pulls every weight towards zero, which is not where the pretrained "
        "knowledge lives; a strong pull moves weights away from it. Penalising `(w - w_pretrained) ** 2` "
        "pulls towards the starting point instead, which is what protects the old skill.",
        topic="forgetting", level=4),
    # ------------------------------------------------------------ augmentation
    out("import torch\n"
        "img = torch.tensor([[1, 2, 3],\n"
        "                    [4, 5, 6]])\n"
        "print(torch.flip(img, dims=[1]).tolist())",
        ["[[3, 2, 1], [6, 5, 4]]", "[[4, 5, 6], [1, 2, 3]]",
         "[[6, 5, 4], [3, 2, 1]]", "[[1, 4], [2, 5], [3, 6]]"], 0,
        "Dimension 0 runs down the rows, dimension 1 runs along each row.",
        "Flipping along dimension 1 reverses the order inside every row, which mirrors the image left to "
        "right: a horizontal flip. The rows themselves stay in place.",
        topic="augmentation", level=1),
    tf("With random augmentation switched on, the network is shown a slightly different version of each "
       "training image in every epoch.", True,
       "The flip, crop or colour change is drawn afresh each time an image is loaded.",
       "Augmentation is applied at random whenever an image is loaded, so the same photo may arrive "
       "flipped in one epoch and cropped differently in the next. The network cannot simply memorise "
       "exact pixels.",
       topic="augmentation", level=1,
       analogy="Practising with a worksheet whose numbers change every time: you have to learn the method, not the answers."),
    mcq("What does it mean for an augmentation to be \"label-preserving\"?",
        ["The changed image still has the same correct answer",
         "The changed image keeps the same size and file name",
         "The label is stored inside the image file as text",
         "The image is changed on the validation set as well"], 0,
        "Think about what the label of the new image should be.",
        "An augmented image is trained on with the original label, so the change must not alter what the "
        "right answer is. A mirrored cat is still a cat; a change that turns one class into another is not "
        "label-preserving.",
        topic="augmentation", level=1),
    out("import torch\n"
        "img = torch.arange(16).reshape(4, 4)\n"
        "crop = img[1:3, 1:3]\n"
        "print(crop.shape, crop.tolist())",
        ["torch.Size([2, 2]) [[5, 6], [9, 10]]", "torch.Size([2, 2]) [[0, 1], [4, 5]]",
         "torch.Size([3, 3]) [[5, 6], [9, 10]]", "torch.Size([2, 2]) [[6, 7], [10, 11]]"], 0,
        "Row 1 of the 4 x 4 grid starts with the value 4. Slices stop before their end index.",
        "The grid holds 0 to 15 in rows of four. Rows 1 and 2, columns 1 and 2, give the middle 2 x 2 "
        "block: [[5, 6], [9, 10]]. A crop is only a slice; a random crop picks the start position at random.",
        topic="augmentation", level=2),
    tf("A model must sort mangoes into ripe (yellow) and unripe (green) from photos. Randomly shifting the "
       "colours of the training images towards green or yellow is a safe augmentation for this task.", False,
       "What is the model supposed to look at here?",
       "Colour is the label here. Shifting the hue can turn a ripe mango into one that looks unripe while "
       "it keeps the label \"ripe\", so the model is trained on wrong examples. The same colour change would "
       "be harmless for telling a mango from a banana by shape.",
       topic="augmentation", level=2),
    mcq("A model reads chest X-rays and must report whether a shadow is in the LEFT or the RIGHT lung. "
        "What does a random horizontal flip do to this training set?",
        ["It creates images whose label is now wrong",
         "It doubles the amount of correct training data",
         "It has no effect, as X-rays are symmetric",
         "It only changes the brightness of the image"], 0,
        "After mirroring, which lung is the shadow in? Which label does the image still carry?",
        "Mirroring moves a left-lung shadow to the right side, but the image keeps the label \"left\". "
        "Either leave the flip out, or swap the label whenever the image is flipped.",
        topic="augmentation", level=2,
        diagram="""
original          flipped
+---------+       +---------+
| L     R |       | R     L |
| #       |  ->   |       # |     label still says "left"
+---------+       +---------+
"""),
    fill("A random crop takes a 28 x 28 window out of a 32 x 32 image. Counting every position the window "
         "can take, there are ____ different crops of one image.", "25",
         "Count the columns where the window's left edge can sit, then do the same for the rows.",
         "The window can start at columns 0 to 4 and rows 0 to 4: 5 * 5 = 25 crops. With a horizontal flip "
         "as well, one image gives 50 variants, which is how augmentation stretches a small dataset.",
         topic="augmentation", level=2),
    out("width = 10\n"
        "x, w = 2, 3            # box covers columns 2, 3, 4\n"
        "new_x = width - (x + w)\n"
        "print(new_x, new_x + w - 1)",
        ["5 7", "2 4", "8 10", "7 9"], 0,
        "Mirror the columns: column 0 becomes column 9. Where do columns 2, 3 and 4 go?",
        "After a horizontal flip of a 10-column image, column c lands at 9 - c, so columns 2, 3, 4 become "
        "7, 6, 5. The box now starts at 5 and ends at 7. For detection, a geometric augmentation must be "
        "applied to the box as well as the image, or the box points at the wrong place.",
        topic="augmentation", level=3),
    mcq("The same saved checkpoint is evaluated three times on the same validation set and scores 81.2%, "
        "83.9% and 82.4%. Nothing was retrained between the runs, and the model is in eval mode each time. "
        "What is the most likely cause?",
        ["Random augmentation is still applied to the validation images",
         "The checkpoint's weights are rounded differently on each load",
         "The validation set is too small to be measured more than once",
         "The learning rate was not set to zero before the evaluation"], 0,
        "Same weights, same images, different score. What else in the pipeline is random?",
        "A fixed model on fixed inputs gives one fixed score. If random crops or flips are left on for "
        "validation, the inputs differ on every run. Validation should use one deterministic preparation, "
        "for example a resize and a centre crop. (A model left in train mode, with dropout active, would "
        "show the same symptom, which is why eval mode is checked first.)",
        topic="augmentation", level=3),
    mcq("A fine-tune uses heavy augmentation (strong crops, colour jitter). At the end, accuracy measured "
        "during training is 71% and validation accuracy is 78%. What is the most reasonable reading?",
        ["Expected: the training images are harder than the validation images",
         "A bug: validation accuracy can never be above training accuracy",
         "A leak: validation images must have been used for the training",
         "Overfitting: the gap between the two numbers is the usual sign"], 0,
        "Compare what the network is shown in training with what it is shown in validation.",
        "Training accuracy is measured on heavily distorted images (and with dropout active); validation "
        "uses clean ones. The clean task is easier, so validation can score higher with no bug. Overfitting "
        "shows the opposite gap: training well above validation. To be sure, score the training images "
        "the way validation is scored (no augmentation, eval mode): that number should not be below 78%.",
        topic="augmentation", level=4),
    # ------------------------------------------------------------ small-data
    mcq("With only 200 labelled images, why does a frozen backbone with a small head usually overfit less "
        "than fine-tuning every layer?",
        ["Far fewer weights are free to memorise the 200 images",
         "A frozen backbone sees each image fewer times per epoch",
         "Frozen layers add random noise that acts like dropout",
         "A small head is trained with a larger validation set"], 0,
        "Overfitting needs freedom. How much freedom does each setup have?",
        "Overfitting is memorising the training examples, and that takes adjustable weights. A linear head "
        "has a few thousand; a full network has millions. Fewer trainable weights leave less room to "
        "memorise a small dataset.",
        topic="small-data", level=1),
    tf("When no more labelled images can be collected, stronger augmentation is one way to reduce "
       "overfitting.", True,
       "What does augmentation do to the number of distinct images the network sees?",
       "Augmentation shows the network new variants of each image, so memorising exact pixels stops "
       "working. It is not as good as genuinely new images, but it is free.",
       topic="small-data", level=1),
    out("import torch.nn as nn\n"
        "def count(m):\n"
        "    return sum(p.numel() for p in m.parameters())\n"
        "small = nn.Linear(64, 4)\n"
        "big = nn.Sequential(nn.Linear(64, 100), nn.ReLU(), nn.Linear(100, 4))\n"
        "print(count(small), count(big))",
        ["260 6904", "256 6800", "260 6500", "260 664"], 0,
        "Linear(a, b) has a * b weights and b biases. Add up both layers of the big head.",
        "Small head: 64 * 4 + 4 = 260. Big head: (64 * 100 + 100) + (100 * 4 + 4) = 6,500 + 404 = 6,904, "
        "about 27 times more to fit from the same data. On a small dataset, try the smaller head first.",
        topic="small-data", level=2),
    tf("With a small dataset it is fine to pick the best checkpoint by its test-set accuracy, because the "
       "test images are never used to compute gradients.", False,
       "Is computing gradients the only way information can flow from data into a model choice?",
       "Choosing a checkpoint is a decision made from data. If the test set makes that decision, its score "
       "is the best of several tries and is too optimistic. Use a validation set for every choice and the "
       "test set once, at the end.",
       topic="small-data", level=2,
       analogy="Taking the same mock test five times and reporting the best mark: the mark no longer says how you would do on a fresh test."),
    fill("A validation set has 40 images. One more image classified correctly raises validation accuracy by "
         "____ percentage points.", "2.5",
         "One image out of 40, as a percentage.",
         "100 / 40 = 2.5 points per image. On a validation set this small, a difference of 2 or 3 points "
         "between two models is one image and tells you very little.",
         topic="small-data", level=2),
    out("photos = [\"p0\", \"p1\", \"p2\", \"p3\"]\n"
        "copies = [(p, k) for p in photos for k in range(3)]\n"
        "train, val = copies[0::2], copies[1::2]\n"
        "in_train = {p for p, k in train}\n"
        "leaked = [p for p, k in val if p in in_train]\n"
        "print(len(val), len(leaked))",
        ["6 6", "6 0", "6 3", "4 4"], 0,
        "Each photo has 3 augmented copies, dealt alternately to train and val. Does any photo end up on one side only?",
        "12 augmented copies are dealt out alternately, so every photo has copies on both sides. All 6 "
        "validation items are variants of photos the model trained on, and validation accuracy will look "
        "better than it is. Split the original photos first; augment only the training side afterwards.",
        topic="small-data", level=3),
    mcq("On a validation set of 25 images, model A scores 84% and model B scores 88%. Each was trained "
        "once. What is the soundest conclusion?",
        ["The gap is one image, so no winner can be named yet",
         "B is better, since 4 points is a large improvement",
         "A is better, since lower validation means less overfit",
         "B is better, but only if B also used more epochs"], 0,
        "Convert both scores into a number of correct images.",
        "84% of 25 is 21 correct and 88% is 22. A one-image difference from a single run is well inside "
        "the noise of the random seed and of which images happened to be in the split. Use "
        "cross-validation or several seeds before choosing.",
        topic="small-data", level=3),
    mcq("A skin-lesion dataset has 1,200 images from 60 patients, about 20 per patient. Images are split at "
        "random, image by image, into training and validation, and the fine-tuned model scores 96% on "
        "validation. On new patients photographed later with the same camera in the same clinic it scores "
        "71%. What is the most likely flaw in the validation?",
        ["Images of one patient sit on both sides of the split",
         "A random split always leaves validation far too small",
         "The validation images were normalised a second time",
         "A fine-tuned model cannot be used on any new patient"], 0,
        "What can the model recognise in a validation image besides the disease?",
        "With about 20 images per patient split at random, nearly every validation patient is also a "
        "training patient. The model can lean on that person's skin tone, lighting and camera, which do "
        "not exist for new patients. Split by patient so that validation asks the real question.",
        topic="small-data", level=4,
        diagram="""
by image:    train: A1 A2 B1 C1 C2 ...   val: A3 B2 C3 ...
             (same patients on both sides -> inflated)
by patient:  train: A1 A2 A3 B1 B2 ...   val: C1 C2 C3 ...
"""),
    # ------------------------------------------------------------ preprocessing
    out("import torch\n"
        "x = torch.tensor([0.5, 1.0, 0.0])\n"
        "mean, std = 0.5, 0.25\n"
        "print(((x - mean) / std).tolist())",
        ["[0.0, 2.0, -2.0]", "[0.0, 0.5, -0.5]", "[0.0, 0.125, -0.125]", "[2.0, 4.0, 0.0]"], 0,
        "Subtract the mean first, then divide by the standard deviation.",
        "Normalising is `(x - mean) / std`. 0.5 becomes 0; 1.0 becomes 0.5 / 0.25 = 2; 0.0 becomes "
        "-0.5 / 0.25 = -2. A value equal to the mean always maps to 0.",
        topic="preprocessing", level=1),
    mcq("Why must images be prepared for a pretrained model in the same way as the images it was trained on?",
        ["Its weights were tuned to inputs with that scale and layout",
         "Its weights are deleted when an input has another scale",
         "PyTorch raises an error for inputs prepared differently",
         "Preparing inputs differently makes each step much slower"], 0,
        "The first layer multiplies the input numbers by fixed, learned weights.",
        "The learned weights expect numbers in a certain range and arrangement. Inputs prepared another "
        "way look to the model like a kind of data it has never seen, and no error warns you: the "
        "predictions are simply worse.",
        topic="preprocessing", level=1,
        analogy="A recipe written for an oven in Celsius gives a ruined cake if the dial is in Fahrenheit, though the oven works fine."),
    tf("If a model was pretrained on images scaled to the range 0 to 1 and then normalised, the images it is "
       "given later, at prediction time, need the same two steps.", True,
       "Does the model know or care whether it is being trained or used?",
       "The weights only work on inputs prepared as in training. That holds for fine-tuning, validation "
       "and live use alike, so the same scaling and normalisation belong in every pipeline that feeds the model.",
       topic="preprocessing", level=1,
       diagram="""
pixels 0-255 -> divide by 255 -> (x - mean) / std -> model
   the same chain for training, validation and live use
"""),
    out("mean, std = 0.5, 0.25\n"
        "pixel = 255                      # a white pixel, stored as 0-255\n"
        "right = (pixel / 255 - mean) / std\n"
        "wrong = (pixel - mean) / std     # forgot to scale to 0-1\n"
        "print(right, wrong)",
        ["2.0 1018.0", "2.0 2.0", "1.0 1018.0", "2.0 509.0"], 0,
        "Work out pixel / 255 first. Then do the same arithmetic without that division.",
        "Scaled properly, white is 1.0 and normalises to (1.0 - 0.5) / 0.25 = 2.0. Without the division "
        "by 255 the same pixel becomes (255 - 0.5) / 0.25 = 1018.0, hundreds of times larger than anything "
        "the model saw in pretraining. The code runs; the predictions are useless.",
        topic="preprocessing", level=2),
    mcq("A frozen backbone was pretrained on photos normalised with the mean and standard deviation of its "
        "pretraining dataset. Which statistics are the safe default for normalising your own photos before "
        "they enter it, and why?",
        ["The pretraining ones: the fixed layers were tuned to that scale",
         "Your own dataset's: a frozen backbone adjusts to any input scale",
         "Each single image's own: then no fixed statistics are needed",
         "None at all: a frozen backbone is meant to read raw 0-255 pixels"], 0,
        "The first layers are fixed. What mapping from pixel value to input number do they expect?",
        "The frozen layers learned what a given input number means under the pretraining normalisation, "
        "and they cannot adjust. Keeping that mapping is the safe default. Other statistics change the "
        "scale the fixed weights see, so they are a change to measure, never something to assume.",
        topic="preprocessing", level=2),
    fill("To display an image that was normalised with mean 0.5 and standard deviation 0.2, the step has "
         "to be undone. A normalised value of 1.5 goes back to the pixel value ____ on the 0-1 scale.", "0.8",
         "Normalising subtracts, then divides. Undo the two steps in the opposite order.",
         "Normalising is z = (x - mean) / std, so undoing it is x = z * std + mean = 1.5 * 0.2 + 0.5 = 0.8. "
         "Plotting a normalised tensor without this step gives strange, washed-out colours, which is a "
         "display problem and not a model problem.",
         topic="preprocessing", level=2),
    out("import torch\n"
        "img = torch.full((3, 2, 2), 0.5)          # 3 channels, 2x2\n"
        "mean = torch.tensor([0.5, 0.25, 0.0]).view(3, 1, 1)\n"
        "std = torch.tensor([0.5, 0.25, 0.5]).view(3, 1, 1)\n"
        "out = (img - mean) / std\n"
        "print(out.shape, out[:, 0, 0].tolist())",
        ["torch.Size([3, 2, 2]) [0.0, 1.0, 1.0]", "torch.Size([3, 2, 2]) [0.0, 0.25, 0.5]",
         "torch.Size([3, 1, 1]) [0.0, 1.0, 1.0]", "torch.Size([3, 2, 2]) [1.0, 2.0, 1.0]"], 0,
        "Each channel has its own mean and std. The (3, 1, 1) shape stretches over the 2 x 2 pixels.",
        "The statistics are shaped (3, 1, 1), so they broadcast over every pixel of their own channel and "
        "the image keeps its shape. Every pixel is 0.5: channel 0 gives (0.5 - 0.5) / 0.5 = 0, channel 1 "
        "gives 0.25 / 0.25 = 1, channel 2 gives 0.5 / 0.5 = 1.",
        topic="preprocessing", level=3),
    mcq("A pretrained model expects colour channels in the order red, green, blue. An image library hands "
        "over arrays in the order blue, green, red, and nobody converts them. What will be observed?",
        ["No error, but lower accuracy, mostly on classes told apart by colour",
         "A shape error on the first forward pass, since the channels differ",
         "No change at all, because convolutions ignore the channel order",
         "Outputs of NaN, because the red channel is read as the blue one"], 0,
        "Both orders have three channels of the same size.",
        "The array has the right shape either way, so nothing fails. The model just sees red where there "
        "is blue: an orange looks blue to it. Shapes and textures still work, so accuracy drops instead "
        "of collapsing, which makes this bug easy to miss.",
        topic="preprocessing", level=3),
    out("trained_vocab = {\"cat\": 0, \"dog\": 1, \"cow\": 2}\n"
        "other_vocab = {\"cow\": 0, \"cat\": 1, \"dog\": 2}\n"
        "ids = [other_vocab[w] for w in [\"cat\", \"dog\"]]\n"
        "id_to_word = {i: w for w, i in trained_vocab.items()}\n"
        "print(ids, [id_to_word[i] for i in ids])",
        ["[1, 2] ['dog', 'cow']", "[0, 1] ['cat', 'dog']", "[1, 2] ['cat', 'dog']", "[0, 1] ['dog', 'cow']"], 0,
        "The ids come from one vocabulary; the model reads them with another.",
        "A text model stores one learned vector per token id. The other tokenizer turns \"cat dog\" into ids "
        "1 and 2, which the model's own vocabulary reads as \"dog cow\". It is the text version of feeding "
        "wrongly normalised pixels: always use the tokenizer the model was trained with.",
        topic="preprocessing", level=3,
        analogy="Looking up a flat number in the register of the wrong building: the number is valid, the person behind the door is not the one you wanted."),
    mcq("A backbone pretrained on 224 x 224 photos is fine-tuned on 32 x 32 images fed at their own size. It "
        "ends in an average over the whole feature map, so the code runs, but accuracy is far below what "
        "others report for this dataset with the same backbone. Which change is most likely to help?",
        ["Resize the images up to about 224 x 224 before the backbone",
         "Crop the images down to 16 x 16 so objects fill the frame",
         "Replace the final averaging step by a larger linear layer",
         "Normalise the images with the mean and std of each batch"], 0,
        "The filters were learned for objects that span a certain number of pixels.",
        "Pretrained filters expect edges, textures and parts at the pixel sizes seen in pretraining. In a "
        "32 x 32 image everything is about seven times smaller, and after the network's repeated "
        "downsampling the last feature map is only a cell or two wide. Upsampling the input restores the scale the features were built for.",
        topic="preprocessing", level=4),
    # ------------------------------------------------------------ domain-shift
    mcq("In transfer learning, what is \"domain shift\"?",
        ["The new data looks different from the data used in pretraining",
         "The new task has fewer classes than the task used in pretraining",
         "The learning rate changes between pretraining and fine-tuning",
         "The model is moved from one machine or server to another"], 0,
        "\"Domain\" here means the kind of data: where it comes from and what it looks like.",
        "A domain is a kind of data, such as everyday photos. Domain shift means the data the model now "
        "meets differs from what it was trained on, for example X-rays or satellite images instead of "
        "photos. The bigger the shift, the less the pretrained features help.",
        topic="domain-shift", level=1),
    mcq("A backbone was pretrained on everyday colour photos. For which of these new tasks is its domain "
        "the closest, so that transfer should work best?",
        ["Photos of Indian street food taken on a phone",
         "Chest X-rays taken in a hospital radiology unit",
         "Spectrograms made from recordings of speech",
         "Radar images of farmland taken by a satellite"], 0,
        "Which of these would not look out of place in a phone's photo gallery?",
        "Food photos are everyday colour photos of solid objects, the same kind of image as the "
        "pretraining data. X-rays, spectrograms and radar images are made by other instruments and obey "
        "other rules, so fewer pretrained features carry over.",
        topic="domain-shift", level=1,
        analogy="A Hindi speaker picks up Marathi faster than Japanese: the closer the new thing is to the old, the more carries over."),
    tf("\"Negative transfer\" means that after fine-tuning, the model has become worse at the original task it "
       "was pretrained on.", False,
       "Negative transfer is judged on the new task, not the old one.",
       "Losing the old task is catastrophic forgetting. Negative transfer is about the NEW task: starting "
       "from the pretrained weights gives a worse result there than not using them at all.",
       topic="domain-shift", level=2,
       analogy="A cricket batter's habits spoiling a first golf swing: the earlier skill gets in the way of the new one."),
    fill("A grey-scale X-ray is a tensor of shape (1, 224, 224), but the pretrained model expects 3 channels. "
         "The simplest fix copies the single channel along the channel dimension, leaving height and width "
         "as they are: `x.repeat(____, 1, 1)`.", "3",
         "repeat takes one count per dimension: how many times to lay that dimension side by side.",
         "`x.repeat(3, 1, 1)` repeats the channel dimension three times and leaves height and width alone. "
         "The model then sees a grey image, which has equal red, green and blue, a kind of input it met in "
         "pretraining.",
         topic="domain-shift", level=2),
    mcq("A team suspects negative transfer: their fine-tuned model, pretrained on photos, does poorly on "
        "sonar images. Which experiment tells them whether pretraining is hurting?",
        ["Train the same model from random weights and compare on one validation set",
         "Fine-tune the pretrained model a second time and compare the two results",
         "Measure the pretrained model's accuracy on the original photo classes",
         "Compare the fine-tuned model's training accuracy with its validation one"], 0,
        "\"Hurting\" compared with what?",
        "Negative transfer is defined against the alternative of not transferring. Only a from-scratch run "
        "of the same model, scored on the same validation data, shows whether the pretrained start is "
        "below, level with or above that alternative.",
        topic="domain-shift", level=2),
    mcq("A clinic has 500 labelled and 30,000 unlabelled ultrasound images. Fine-tuning a photo-pretrained "
        "backbone on the 500 barely beats training from scratch. Which plan makes the best use of what "
        "they have?",
        ["Pretrain on the 30,000 unlabelled images, then fine-tune on the 500",
         "Fine-tune the photo backbone on the 500 images for ten times longer",
         "Add the 30,000 unlabelled images to training with random labels",
         "Drop the unlabelled images, since training can only use labels"], 0,
        "Which resource matches the target domain and is not being used?",
        "The photo features do not suit ultrasound, and 500 labels cannot build better ones. The 30,000 "
        "unlabelled images are in the right domain: self-supervised pretraining (learning from the images "
        "themselves, with no labels) builds ultrasound features, which the 500 labels then fine-tune.",
        topic="domain-shift", level=3),
    mcq("An audio classifier is fine-tuned from a photo-pretrained backbone on spectrograms (time runs left "
        "to right, pitch runs bottom to top). Which photo-style augmentation is most likely to damage the "
        "labels?",
        ["A vertical flip, which swaps low pitches with high ones",
         "A small shift left or right, which moves the sound in time",
         "A slight change of overall brightness, like a volume change",
         "A random crop along the time axis that keeps most of the clip"], 0,
        "In a photo, up and down are just positions. What do they mean here?",
        "In a spectrogram the vertical axis is pitch. Flipping it turns a deep voice into a high one and "
        "produces sounds that do not exist, while the label stays. Shifting or cropping in time and a mild "
        "loudness change keep the sound recognisable.",
        topic="domain-shift", level=3,
        diagram="""
pitch ^                    pitch ^
 high |  . .                high |  ####
      |                          |
  low |  ####                low |  . .
      +--------> time            +--------> time
        original                   vertical flip
"""),
    out("import torch, torch.nn as nn\n"
        "torch.manual_seed(0)\n"
        "rgb = nn.Conv2d(3, 8, 3, bias=False)\n"
        "gray = nn.Conv2d(1, 8, 3, bias=False)\n"
        "with torch.no_grad():\n"
        "    gray.weight.copy_(rgb.weight.sum(dim=1, keepdim=True))\n"
        "x = torch.rand(1, 1, 5, 5)\n"
        "same = torch.allclose(gray(x), rgb(x.repeat(1, 3, 1, 1)), atol=1e-5)\n"
        "print(gray.weight.shape, same)",
        ["torch.Size([8, 1, 3, 3]) True", "torch.Size([8, 1, 3, 3]) False",
         "torch.Size([8, 3, 3, 3]) True", "torch.Size([1, 8, 3, 3]) False"], 0,
        "A convolution adds up weight * input over the channels. What if all three channels hold the same image?",
        "A conv weight is (out channels, in channels, height, width). Summing over the 3 input channels "
        "leaves (8, 1, 3, 3). For a grey image copied into 3 channels, w_r * x + w_g * x + w_b * x equals "
        "(w_r + w_g + w_b) * x, so the 1-channel layer gives the same output: a pretrained first layer "
        "adapted to grey input without losing anything.",
        topic="domain-shift", level=4),
    # ------------------------------------------------------------ recipe
    mcq("Which order of work is the soundest for a new fine-tuning project?",
        ["Frozen-backbone baseline, tiny-batch check, then unfreeze with a small rate",
         "Unfreeze everything with a large rate, then add a baseline if results are poor",
         "Tune the augmentation and schedule first, then train the head for the first time",
         "Tiny-batch check, then full fine-tuning, then a frozen baseline at the very end"], 0,
        "Start with what is quickest and hardest to get wrong.",
        "Begin with the simplest model that can work (a frozen backbone and a new head) to get a number to "
        "beat. Check that the training code can learn at all on a handful of examples. Only then give the "
        "model more freedom, and compare every change with the baseline.",
        topic="recipe", level=1,
        analogy="Before tuning a slow query, note how long the plain version takes; otherwise \"faster\" has nothing to be measured against.",
        diagram="""
[1 frozen baseline] -> [2 tiny-batch check] -> [3 unfreeze,
   a number to beat      is the code right?      small lr]
"""),
    fill("A classifier has 4 classes with the same number of images each. A model that has learned nothing "
         "and guesses at random is right about ____ percent of the time.", "25",
         "One guess in how many is right?",
         "Random guessing among 4 balanced classes is right 1 time in 4: 25%. This is chance level. A "
         "baseline that scores about chance has learned nothing, which points to a bug before it points "
         "to a weak model.",
         topic="recipe", level=1),
    tf("If a model reaches 100% accuracy when trained on a single batch of 8 images, that shows it will "
       "generalise well to new images.", False,
       "What does memorising 8 images prove, and what does it not?",
       "Memorising a tiny batch is a test of the code: the data, labels, loss and optimizer are wired so "
       "that learning can happen. It says nothing about new images; any large network can memorise 8 "
       "examples.",
       topic="recipe", level=2),
    mcq("A frozen pretrained backbone with a new head is trained on 5 balanced classes of ordinary product "
        "photos. Validation accuracy ends at 21%. What should be done next?",
        ["Look for a bug in the labels or the preprocessing",
         "Unfreeze the whole backbone and train it for longer",
         "Accept 21% as the baseline and move on to tuning",
         "Collect several times more photos for each class"], 0,
        "What would random guessing score on 5 balanced classes?",
        "Chance level for 5 balanced classes is 20%, so 21% means nothing was learned. Pretrained features "
        "on ordinary photos should do far better, so something is broken: shuffled labels, wrong "
        "normalisation, a head that is not training. More freedom or more data on top of a bug wastes time.",
        topic="recipe", level=2),
    mcq("A fine-tuning script swaps in a new head, runs the freezing loop below and builds the optimizer "
        "from `model.parameters()`. The first `loss.backward()` fails with \"element 0 of tensors does not "
        "require grad and does not have a grad_fn\". What is the cause?",
        ["The loop froze the new head too, so nothing is left to train",
         "The optimizer was handed frozen weights, which it rejects",
         "The loss is a single number, so it cannot be differentiated",
         "The model is in eval mode, which switches off all gradients"], 0,
        "Which parameters does the loop reach, now that the head is already part of the model?",
        "The loop runs over every parameter, the new head included. With nothing trainable, the forward "
        "pass builds no graph, the loss is a plain number and `backward()` has nothing to differentiate. "
        "An optimizer accepts frozen weights and simply skips them, and eval mode does not stop gradients.",
        code="for p in model.parameters():\n    p.requires_grad = False",
        lang="text", topic="recipe", level=3),
    mcq("A frozen-backbone baseline scores 84%. Fine-tuning all layers with a small learning rate and a "
        "batch size of 4 (the images are large) scores 79%, and validation accuracy jumps up and down between "
        "epochs. The backbone has BatchNorm layers. What is the most likely cause?",
        ["BatchNorm statistics are being re-estimated from batches of 4",
         "A batch of 4 makes the gradients of the head exactly zero",
         "The small learning rate has erased the pretrained features",
         "BatchNorm layers cannot be used once a backbone is unfrozen"], 0,
        "In train mode, what does BatchNorm compute its mean and variance from?",
        "In train mode BatchNorm normalises with the current batch and updates its running statistics from "
        "it. Four images give a very noisy mean and variance, which replaces the good pretrained "
        "statistics. Keeping the BatchNorm layers in eval mode during fine-tuning usually fixes it.",
        topic="recipe", level=3),
    out("import torch, torch.nn as nn\n"
        "model = nn.Sequential(nn.Linear(4, 3), nn.ReLU(), nn.Linear(3, 5))\n"
        "opt = torch.optim.SGD(model.parameters(), lr=0.1)\n"
        "model[2] = nn.Linear(3, 2)             # new head, added too late\n"
        "before = model[2].weight.clone()\n"
        "model(torch.ones(2, 4)).sum().backward()\n"
        "opt.step()\n"
        "print(model[2].weight.grad is None,\n"
        "      torch.equal(model[2].weight, before))",
        ["False True", "False False", "True True", "True False"], 0,
        "The optimizer was built before the swap. Which tensors does it hold?",
        "An optimizer keeps the parameter tensors it was given when it was created: here, those of the OLD "
        "head. The new head is part of the model, so it gets a gradient (`.grad` is not None), but no "
        "optimizer ever applies it, so its weights do not change. Build the optimizer after the model is final.",
        topic="recipe", level=4,
        analogy="A courier who still has your old address: the parcels keep going to a house nobody lives in."),
    mcq("A frozen-backbone script scores 84%. A separate fine-tuning script, with the backbone unfrozen, "
        "scores 78%. Which single experiment best separates \"the learning rate is hurting\" from \"the two "
        "scripts differ in some other way\"?",
        ["Run the fine-tuning script with the backbone's learning rate set to zero",
         "Run the fine-tuning script for twice as many epochs as it had before",
         "Run the frozen-backbone script once more with a different random seed",
         "Run the fine-tuning script with a learning rate that is ten times larger"], 0,
        "Make the two scripts do, in principle, the same thing, and see whether they agree.",
        "With a backbone rate of zero the fine-tuning script should reproduce the frozen baseline. If it "
        "still scores about 78%, the cause is elsewhere in that script (BatchNorm mode, augmentation, "
        "preprocessing). If it returns to about 84%, the backbone updates are the problem: lower the rate "
        "or unfreeze less.",
        topic="recipe", level=4),
]
