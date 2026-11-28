# PlantDoc Dataset Issues

All issues below were found automatically by `training/prepare_dataset.py`. No source file was deleted or renamed in the repository; exclusions only affect which files are used for modelling.

## 1. Unreadable / corrupted images

- None found.

## 2. Blank images

- None found.

## 3. Windows filename problems

128 files were written with a Windows-safe local name:

- `test/Bell_pepper leaf/IMG_1629.JPG?1507122477.jpg` -> `test/Bell_pepper leaf/IMG_1629.JPG_1507122477.jpg`
- `test/Bell_pepper leaf/why-are-my-pepper-plants-yellow-yellow-pepper-plants-yellow-leaves-green-veins-pepper-plants-yellow-veins.jpg` -> `test/Bell_pepper leaf/why-are-my-pepper-plants-yellow-yellow-pepper-plants-yellow-leaves-green-veins-pepper-plan_f805e658.jpg`
- `test/Corn Gray leaf spot/show_picture.asp?id=aaaaaaaaaaogcqq&w2=420&h2=378&clip=center,420,378&meta=0.jpg` -> `test/Corn Gray leaf spot/show_picture.asp_id=aaaaaaaaaaogcqq&w2=420&h2=378&clip=center,420,378&meta=0.jpg`
- `test/Potato leaf late blight/1421_0.jpeg?itok=FMtmgePj.jpg` -> `test/Potato leaf late blight/1421_0.jpeg_itok=FMtmgePj.jpg`
- `test/grape leaf/grape-leaf-picture-id119212425?k=6&m=119212425&s=612x612&w=0&h=8RZBWGcvXe4tAwhhvYZVFzWyRyiN5iTxKfWBpPT1FcU=.jpg` -> `test/grape leaf/grape-leaf-picture-id119212425_k=6&m=119212425&s=612x612&w=0&h=8RZBWGcvXe4tAwhhvYZVFzWyRyi_a3c2f72b.jpg`
- `test/grape leaf/latest?cb=20100621160325.jpg` -> `test/grape leaf/latest_cb=20100621160325.jpg`
- `train/Apple Scab Leaf/01Apple-scab-2-Venturia-inaequalis.ashx?w=600&h=408&bc=ffffff.jpg` -> `train/Apple Scab Leaf/01Apple-scab-2-Venturia-inaequalis.ashx_w=600&h=408&bc=ffffff.jpg`
- `train/Apple Scab Leaf/6A642AA3-1DB1-4413-B0B6-7FBB68A5904A_original.jpeg?1528657579.jpg` -> `train/Apple Scab Leaf/6A642AA3-1DB1-4413-B0B6-7FBB68A5904A_original.jpeg_1528657579.jpg`
- `train/Apple Scab Leaf/Apple_scab.jpg?t=1473441220256&width=300&height=200&name=Apple_scab.jpg` -> `train/Apple Scab Leaf/Apple_scab.jpg_t=1473441220256&width=300&height=200&name=Apple_scab.jpg`
- `train/Apple Scab Leaf/IMG_3166_1500x1500%253E.JPG?1473520197.jpg` -> `train/Apple Scab Leaf/IMG_3166_1500x1500%253E.JPG_1473520197.jpg`
- `train/Apple Scab Leaf/branch-with-ill-leaf-of-apple-scab-disease-picture-id928917010?k=6&m=928917010&s=612x612&w=0&h=UY6EBbnGkTzVcp4Tm8myYO7KoIOtrZo3VRDrd91qslo=.jpg` -> `train/Apple Scab Leaf/branch-with-ill-leaf-of-apple-scab-disease-picture-id928917010_k=6&m=928917010&s=612x612&w_23fe356d.jpg`
- `train/Apple leaf/apple-tree-branch-blossom-plant-fruit-berry-leaf-flower-food-green-produce-evergreen-flora-sad-shrub-apples-branch-with-apples-flowering-plant-rose-family-acerola-malpighia-woody-plant-land-plant-928225.jpg` -> `train/Apple leaf/apple-tree-branch-blossom-plant-fruit-berry-leaf-flower-food-green-produce-evergreen-flora_e9d90bd8.jpg`
- `train/Apple leaf/apple-tree-branch-plant-fruit-leaf-flower-food-green-produce-flora-immature-apple-tree-flowering-plant-wild-apple-tree-apple-gear-land-plant-606389.jpg` -> `train/Apple leaf/apple-tree-branch-plant-fruit-leaf-flower-food-green-produce-flora-immature-apple-tree-flo_14072d01.jpg`
- `train/Apple leaf/green-leaf-picture-id177130309?b=1&k=6&m=177130309&s=612x612&w=0&h=VP3U0AM5j0fvQqOwuI5f7cmb2Ji88mVep0eoXQaJRfs=.jpg` -> `train/Apple leaf/green-leaf-picture-id177130309_b=1&k=6&m=177130309&s=612x612&w=0&h=VP3U0AM5j0fvQqOwuI5f7cm_b904ed7f.jpg`
- `train/Apple leaf/leaves-isolated-on-white-background-picture-id537925565?k=6&m=537925565&s=612x612&w=0&h=Ogzc4YHTI4i4q9aiTIG6Zq2sAMv6xTKiDlCmYANlzK8=.jpg` -> `train/Apple leaf/leaves-isolated-on-white-background-picture-id537925565_k=6&m=537925565&s=612x612&w=0&h=Og_5f8adc8e.jpg`
- `train/Apple leaf/ripe-red-apple-with-green-leaf-isolated-on-white-picture-id184640296?s=612x612.jpg` -> `train/Apple leaf/ripe-red-apple-with-green-leaf-isolated-on-white-picture-id184640296_s=612x612.jpg`
- `train/Apple leaf/ripe-red-apple-with-leaf-picture-id117485645?b=1&k=6&m=117485645&s=612x612&w=0&h=Ii96HYzF-2E5ky-IcXbVhvEFvU28o0rlkwagb7T6LhY=.jpg` -> `train/Apple leaf/ripe-red-apple-with-leaf-picture-id117485645_b=1&k=6&m=117485645&s=612x612&w=0&h=Ii96HYzF-_1c769f9b.jpg`
- `train/Apple leaf/stock-photo-apple-leaves-isolated-on-a-white-background-leaf-from-an-apple-tree-cut-from-background-520909219.jpg` -> `train/Apple leaf/stock-photo-apple-leaves-isolated-on-a-white-background-leaf-from-an-apple-tree-cut-from-b_0e492820.jpg`
- `train/Apple leaf/stock-photo-one-green-leaf-of-apple-tree-isolated-on-white-background-close-up-studio-photography-102522179.jpg` -> `train/Apple leaf/stock-photo-one-green-leaf-of-apple-tree-isolated-on-white-background-close-up-studio-phot_f8a61373.jpg`
- `train/Apple leaf/stock-photo-whole-ripe-green-apple-with-apple-leaf-and-green-apple-half-isolated-on-white-background-with-566226067.jpg` -> `train/Apple leaf/stock-photo-whole-ripe-green-apple-with-apple-leaf-and-green-apple-half-isolated-on-white-_67a56443.jpg`
- `train/Apple rust leaf/apple-leaf-rust-and-cedar-apple-roestella-pirata-report-of-the-of-picture-id629456105?s=612x612.jpg` -> `train/Apple rust leaf/apple-leaf-rust-and-cedar-apple-roestella-pirata-report-of-the-of-picture-id629456105_s=612x612.jpg`
- `train/Apple rust leaf/car1.jpg` -> `train/Apple rust leaf/car1__case1.jpg`
- `train/Apple rust leaf/cedar_apple_rust_3.JPG?1362772840.jpg` -> `train/Apple rust leaf/cedar_apple_rust_3.JPG_1362772840.jpg`
- `train/Apple rust leaf/stock-photo-apple-leaf-damaged-by-apple-rust-mite-a-common-arthropod-in-european-apple-orchards-galls-698959369.jpg` -> `train/Apple rust leaf/stock-photo-apple-leaf-damaged-by-apple-rust-mite-a-common-arthropod-in-european-apple-orc_13585d67.jpg`
- `train/Bell_pepper leaf spot/IMG_6029-001_1500x1500%253E.JPG?1403119544.jpg` -> `train/Bell_pepper leaf spot/IMG_6029-001_1500x1500%253E.JPG_1403119544.jpg`
- `train/Bell_pepper leaf spot/file.php?id=5336&t=1.jpg` -> `train/Bell_pepper leaf spot/file.php_id=5336&t=1.jpg`
- `train/Bell_pepper leaf spot/image_1500x1500%253E.jpeg?1467983528.jpg` -> `train/Bell_pepper leaf spot/image_1500x1500%253E.jpeg_1467983528.jpg`
- `train/Bell_pepper leaf spot/image_1500x1500%253E.jpeg?1472603885.jpg` -> `train/Bell_pepper leaf spot/image_1500x1500%253E.jpeg_1472603885.jpg`
- `train/Bell_pepper leaf spot/image_300x300%2523.jpeg?1472603885.jpg` -> `train/Bell_pepper leaf spot/image_300x300%2523.jpeg_1472603885.jpg`
- `train/Bell_pepper leaf spot/image_300x300%2523.jpeg?1472603886.jpg` -> `train/Bell_pepper leaf spot/image_300x300%2523.jpeg_1472603886.jpg`
- `train/Bell_pepper leaf spot/image_original.jpeg?1472603885.jpg` -> `train/Bell_pepper leaf spot/image_original.jpeg_1472603885.jpg`
- `train/Bell_pepper leaf spot/image_original.jpeg?1472603886.jpg` -> `train/Bell_pepper leaf spot/image_original.jpeg_1472603886.jpg`
- `train/Bell_pepper leaf spot/pepper-plant-leaves-holes-in-pepper-plant-leaves-holes-in-pepper-plant-leaves-small-holes-in-pepper-plant-leaves-pepper-plant-leaves-eaten.jpg` -> `train/Bell_pepper leaf spot/pepper-plant-leaves-holes-in-pepper-plant-leaves-holes-in-pepper-plant-leaves-small-holes-_cd22250c.jpg`
- `train/Bell_pepper leaf spot/pepper-plant-leaves-turning-yellow-plants-turning-yellow-pepper-plant-leaves-turning-yellow-with-brown-spots.jpg` -> `train/Bell_pepper leaf spot/pepper-plant-leaves-turning-yellow-plants-turning-yellow-pepper-plant-leaves-turning-yello_170af415.jpg`
- `train/Bell_pepper leaf/DSCN5835_original.JPG?1472909566.jpg` -> `train/Bell_pepper leaf/DSCN5835_original.JPG_1472909566.jpg`
- `train/Bell_pepper leaf/IMG_3891.JPG?1492073147.jpg` -> `train/Bell_pepper leaf/IMG_3891.JPG_1492073147.jpg`
- `train/Bell_pepper leaf/file.php?id=18598&t=1.jpg` -> `train/Bell_pepper leaf/file.php_id=18598&t=1.jpg`
- `train/Bell_pepper leaf/image_1500x1500%253E.jpeg?1472959493.jpg` -> `train/Bell_pepper leaf/image_1500x1500%253E.jpeg_1472959493.jpg`
- `train/Bell_pepper leaf/pepper-plant-leaves-green-bell-pepper-seedlings-growing-in-dark-brown-soil-in-the-sunshine-with-a-white-my-pepper-plant-leaves-are-being-eaten.jpg` -> `train/Bell_pepper leaf/pepper-plant-leaves-green-bell-pepper-seedlings-growing-in-dark-brown-soil-in-the-sunshine_e0430152.jpg`
- `train/Bell_pepper leaf/white-pepper-plant-white-pepper-plant-piper-black-pepper-white-bell-pepper-plants-for-sale-pepper-plant-has-white-leaves.jpg` -> `train/Bell_pepper leaf/white-pepper-plant-white-pepper-plant-piper-black-pepper-white-bell-pepper-plants-for-sale_d5fe55e5.jpg`
- `train/Blueberry leaf/Blueberry_Damage_1_original.JPG?1472642168.jpg` -> `train/Blueberry leaf/Blueberry_Damage_1_original.JPG_1472642168.jpg`
- `train/Blueberry leaf/Blueberry_Damage_2_original.JPG?1431126657.jpg` -> `train/Blueberry leaf/Blueberry_Damage_2_original.JPG_1431126657.jpg`
- `train/Blueberry leaf/IMG_0002_original.JPG?1500100269.jpg` -> `train/Blueberry leaf/IMG_0002_original.JPG_1500100269.jpg`
- `train/Blueberry leaf/IMG_0017_original.JPG?1500100270.jpg` -> `train/Blueberry leaf/IMG_0017_original.JPG_1500100270.jpg`
- `train/Blueberry leaf/blueberry-leaf.jpg` -> `train/Blueberry leaf/blueberry-leaf__case1.jpg`
- `train/Blueberry leaf/blueberry-leaves.jpg` -> `train/Blueberry leaf/blueberry-leaves__case1.jpg`
- `train/Blueberry leaf/image_1500x1500%253E.jpeg?1472756546.jpg` -> `train/Blueberry leaf/image_1500x1500%253E.jpeg_1472756546.jpg`
- `train/Blueberry leaf/image_1500x1500%253E.jpeg?1472756548.jpg` -> `train/Blueberry leaf/image_1500x1500%253E.jpeg_1472756548.jpg`
- `train/Blueberry leaf/plant-fruit-berry-leaf-flower-food-herb-produce-blueberry-botany-flora-plants-wildflower-shrub-macro-photography-wipes-flowering-plant-bilberry-huckleberry-dayflower-land-plant-dayflower-family-1090218.jpg` -> `train/Blueberry leaf/plant-fruit-berry-leaf-flower-food-herb-produce-blueberry-botany-flora-plants-wildflower-s_528d4df9.jpg`
- `train/Cherry leaf/IMG_5892_original.JPG?1500348823.jpg` -> `train/Cherry leaf/IMG_5892_original.JPG_1500348823.jpg`
- `train/Cherry leaf/tree-branch-blossom-plant-fruit-berry-leaf-flower-ripe-food-red-produce-botany-flora-leaves-shrub-fruits-bing-cherry-cherries-flowering-plant-rose-family-fruity-cherry-harvest-sweet-cherry-land-plant-913933.jpg` -> `train/Cherry leaf/tree-branch-blossom-plant-fruit-berry-leaf-flower-ripe-food-red-produce-botany-flora-leave_6bd86607.jpg`
- `train/Corn Gray leaf spot/7176752.jpeg?351.jpg` -> `train/Corn Gray leaf spot/7176752.jpeg_351.jpg`
- `train/Corn Gray leaf spot/GetFile.aspx?guid=fb78e057-33b3-4901-b836-e08e45889f6f.jpg` -> `train/Corn Gray leaf spot/GetFile.aspx_guid=fb78e057-33b3-4901-b836-e08e45889f6f.jpg`
- `train/Corn Gray leaf spot/IMG_0004.JPG?itok=tv_vWPMi.jpg` -> `train/Corn Gray leaf spot/IMG_0004.JPG_itok=tv_vWPMi.jpg`
- `train/Corn leaf blight/2159_0.jpeg?itok=eBFRbolm.jpg` -> `train/Corn leaf blight/2159_0.jpeg_itok=eBFRbolm.jpg`
- `train/Corn leaf blight/Southern-Corn-Leaf-Blight-USDA.ashx?w=770.jpg` -> `train/Corn leaf blight/Southern-Corn-Leaf-Blight-USDA.ashx_w=770.jpg`
- `train/Corn leaf blight/agriculture-crop-disease-northern-corn-leaf-blight-fungus-exserohilum-turcicum-closeup-of-lesions-on-corn-leaves-texas-usa-x74mbx.jpg` -> `train/Corn leaf blight/agriculture-crop-disease-northern-corn-leaf-blight-fungus-exserohilum-turcicum-closeup-of-_394afb36.jpg`
- `train/Corn leaf blight/image_1500x1500%253E.jpeg?1473988930.jpg` -> `train/Corn leaf blight/image_1500x1500%253E.jpeg_1473988930.jpg`
- `train/Corn leaf blight/image_1500x1500%253E.jpeg?1473988931.jpg` -> `train/Corn leaf blight/image_1500x1500%253E.jpeg_1473988931.jpg`
- `train/Corn leaf blight/northern-corn-leaf-blight.jpg` -> `train/Corn leaf blight/northern-corn-leaf-blight__case1.jpg`
- `train/Corn leaf blight/show_picture.asp?id=aaaaaaaaaanoroz&w=524.jpg` -> `train/Corn leaf blight/show_picture.asp_id=aaaaaaaaaanoroz&w=524.jpg`
- `train/Corn leaf blight/stock-photo-northern-corn-leaf-blight-nclb-is-a-foliar-disease-of-corn-maize-caused-by-exserohilum-turcicum-592778840.jpg` -> `train/Corn leaf blight/stock-photo-northern-corn-leaf-blight-nclb-is-a-foliar-disease-of-corn-maize-caused-by-exs_ba79cba9.jpg`
- `train/Corn leaf blight/stock-photo-northern-corn-leaf-blight-nclb-is-a-foliar-disease-of-corn-maize-caused-by-exserohilum-turcicum-592778861.jpg` -> `train/Corn leaf blight/stock-photo-northern-corn-leaf-blight-nclb-is-a-foliar-disease-of-corn-maize-caused-by-exs_44fbce1d.jpg`
- `train/Corn leaf blight/stock-photo-northern-corn-leaf-blight-nclb-is-a-foliar-disease-of-corn-maize-caused-by-exserohilum-turcicum-592778870.jpg` -> `train/Corn leaf blight/stock-photo-northern-corn-leaf-blight-nclb-is-a-foliar-disease-of-corn-maize-caused-by-exs_87f3c0a2.jpg`
- `train/Corn leaf blight/stock-photo-northern-corn-leaf-blight-nclb-is-a-foliar-disease-of-corn-maize-caused-by-exserohilum-turcicum-592778882.jpg` -> `train/Corn leaf blight/stock-photo-northern-corn-leaf-blight-nclb-is-a-foliar-disease-of-corn-maize-caused-by-exs_2375f3b0.jpg`
- `train/Corn rust leaf/GetStoredImage?symbolicName=originalX19261YsiteXDTNYcatalogXcatalog%20&category=CMS.jpg` -> `train/Corn rust leaf/GetStoredImage_symbolicName=originalX19261YsiteXDTNYcatalogXcatalog%20&category=CMS.jpg`
- `train/Corn rust leaf/Southern%20corn%20rust.ashx?w=600.jpg` -> `train/Corn rust leaf/Southern%20corn%20rust.ashx_w=600.jpg`
- `train/Corn rust leaf/Southern-Corn-Rust.ashx?w=770.jpg` -> `train/Corn rust leaf/Southern-Corn-Rust.ashx_w=770.jpg`
- `train/Corn rust leaf/corn-southern-rust-pustules.JPG?itok=VXIzyv8m.jpg` -> `train/Corn rust leaf/corn-southern-rust-pustules.JPG_itok=VXIzyv8m.jpg`
- `train/Peach leaf/image_original.jpeg?1473123508.jpg` -> `train/Peach leaf/image_original.jpeg_1473123508.jpg`
- `train/Peach leaf/peach-leaf.jpg` -> `train/Peach leaf/peach-leaf__case1.jpg`
- `train/Potato leaf early blight/1421_0.jpeg?itok=FMtmgePj.jpg` -> `train/Potato leaf early blight/1421_0.jpeg_itok=FMtmgePj.jpg`
- `train/Potato leaf early blight/Early%20Blight%20-%20Potatoes.ashx?w=350.jpg` -> `train/Potato leaf early blight/Early%20Blight%20-%20Potatoes.ashx_w=350.jpg`
- `train/Potato leaf early blight/potato-blight-phytophora-infestans-close-up-of-infected-leaf-showing-a60hxn.jpg` -> `train/Potato leaf early blight/potato-blight-phytophora-infestans-close-up-of-infected-leaf-showing-a60hxn__case1.jpg`
- `train/Raspberry leaf/IMG_7182_original.JPG?1493665266.jpg` -> `train/Raspberry leaf/IMG_7182_original.JPG_1493665266.jpg`
- `train/Raspberry leaf/green-leaves-cherry-raspberry-isolated-white-backgro-fresh-background-light-veins-close-up-herbarium-75513107.jpg` -> `train/Raspberry leaf/green-leaves-cherry-raspberry-isolated-white-backgro-fresh-background-light-veins-close-up_9a53bea2.jpg`
- `train/Soyabean leaf/SOYBEANS_2_1500x1500%253E.JPG?1474027789.jpg` -> `train/Soyabean leaf/SOYBEANS_2_1500x1500%253E.JPG_1474027789.jpg`
- `train/Soyabean leaf/close-up-shot-of-soy-leaves-glistening-in-the-sunshine-picture-id157639700?s=612x612.jpg` -> `train/Soyabean leaf/close-up-shot-of-soy-leaves-glistening-in-the-sunshine-picture-id157639700_s=612x612.jpg`
- `train/Soyabean leaf/soybean-leaf-picture-id136581201?s=612x612.jpg` -> `train/Soyabean leaf/soybean-leaf-picture-id136581201_s=612x612.jpg`
- `train/Squash Powdery mildew leaf/1846.400x400_4.jpeg?itok=845CLslG.jpg` -> `train/Squash Powdery mildew leaf/1846.400x400_4.jpeg_itok=845CLslG.jpg`
- `train/Squash Powdery mildew leaf/dusty-mildew-on-plants-control-powdery-mildew-identifying-powdery-mildew-plant-spray-powdery-mildew-jade-plant-treatment.jpg` -> `train/Squash Powdery mildew leaf/dusty-mildew-on-plants-control-powdery-mildew-identifying-powdery-mildew-plant-spray-powde_953a48b0.jpg`
- `train/Squash Powdery mildew leaf/dusty-mildew-on-plants-powdery-mildew-on-a-courgette-leaf-treat-downy-mildew-plants-controlling-powdery-mildew-on-squash-plants.jpg` -> `train/Squash Powdery mildew leaf/dusty-mildew-on-plants-powdery-mildew-on-a-courgette-leaf-treat-downy-mildew-plants-contro_4ab97b94.jpg`
- `train/Squash Powdery mildew leaf/file.php?id=16321&t=1.jpg` -> `train/Squash Powdery mildew leaf/file.php_id=16321&t=1.jpg`
- `train/Squash Powdery mildew leaf/powdery-mildew-on-squash-plants-you-can-prevent-powdery-mildew-disease-by-avoiding-overhead-sprinkling-and-watering-in-the-morning-rather-than-evening-forum-news-service-file-photo-what-causes-powdery.jpg` -> `train/Squash Powdery mildew leaf/powdery-mildew-on-squash-plants-you-can-prevent-powdery-mildew-disease-by-avoiding-overhea_f1570bdd.jpg`
- `train/Squash Powdery mildew leaf/what-is-powdery-mildew-on-plants-mild-powdery-mildew-that-will-appear-on-most-squash-leaves-during-the-mid-summer-powdery-mildew-plant-spray-powdery-mildew-on-tomato-plant-leaves.jpg` -> `train/Squash Powdery mildew leaf/what-is-powdery-mildew-on-plants-mild-powdery-mildew-that-will-appear-on-most-squash-leave_1eefd6d1.jpg`
- `train/Squash Powdery mildew leaf/white-mold-on-squash-plants-powdery-mildew-on-plant-leaves-how-to-get-rid-of-white-mold-on-squash-plants-white-mold-on-squash-plants.jpg` -> `train/Squash Powdery mildew leaf/white-mold-on-squash-plants-powdery-mildew-on-plant-leaves-how-to-get-rid-of-white-mold-on_61f82fec.jpg`
- `train/Strawberry leaf/green-strawberry-leaf-isolated-on-white-picture-id623362994?k=6&m=623362994&s=612x612&w=0&h=l350NQvVUUsLkRD1jOeEDnUledIWPjFXi86jd_Uv0OE=.jpg` -> `train/Strawberry leaf/green-strawberry-leaf-isolated-on-white-picture-id623362994_k=6&m=623362994&s=612x612&w=0&_fe7fd583.jpg`
- `train/Strawberry leaf/green-strawberry-leaf-isolated-on-white-picture-id654400974?k=6&m=654400974&s=612x612&w=0&h=x97U-8miyZxfXvAUVMbPGGj6_Lt-p35dVXiu1zuBt-Q=.jpg` -> `train/Strawberry leaf/green-strawberry-leaf-isolated-on-white-picture-id654400974_k=6&m=654400974&s=612x612&w=0&_35e5c96a.jpg`
- `train/Strawberry leaf/green-strawberry-leaf-isolated-on-white-picture-id692328988?k=6&m=692328988&s=612x612&w=0&h=604VCrDe3mbN0c6LZZSBBvm4iMdWh1wcb3KHDX6CVRE=.jpg` -> `train/Strawberry leaf/green-strawberry-leaf-isolated-on-white-picture-id692328988_k=6&m=692328988&s=612x612&w=0&_dd80b388.jpg`
- `train/Strawberry leaf/stock-photo-fresh-green-strawberry-leaf-isolated-on-white-background-strawberry-leaf-with-clipping-path-630981155.jpg` -> `train/Strawberry leaf/stock-photo-fresh-green-strawberry-leaf-isolated-on-white-background-strawberry-leaf-with-_780eba6a.jpg`
- `train/Strawberry leaf/strawberry-leaf-isolated-on-white-background-picture-id487562700?k=6&m=487562700&s=612x612&w=0&h=uJYH7WuQOtfgoSp4EKzGuRPXoejL470Pkh_zMoIJYEs=.jpg` -> `train/Strawberry leaf/strawberry-leaf-isolated-on-white-background-picture-id487562700_k=6&m=487562700&s=612x612_bdb75f72.jpg`
- `train/Strawberry leaf/strawberry-plant-leaves-the-distorted-wrinkled-leaves-are-showing-signs-of-cold-damage-the-older-and-younger-leaves-around-them-are-normal-looking-strawberry-plant-leaves-turn-red.jpg` -> `train/Strawberry leaf/strawberry-plant-leaves-the-distorted-wrinkled-leaves-are-showing-signs-of-cold-damage-the_e87b55c3.jpg`
- `train/Tomato Early blight leaf/1058_0.jpeg?itok=OQkdtxgv.jpg` -> `train/Tomato Early blight leaf/1058_0.jpeg_itok=OQkdtxgv.jpg`
- `train/Tomato Early blight leaf/Early_blight_1.jpg?1376579808.jpg` -> `train/Tomato Early blight leaf/Early_blight_1.jpg_1376579808.jpg`
- `train/Tomato Early blight leaf/Tomato-diseases-prevention-treatment.-Early-blight..jpg` -> `train/Tomato Early blight leaf/Tomato-diseases-prevention-treatment.-Early-blight.jpg`
- `train/Tomato Early blight leaf/early%20blight%20%283%29.jpg?itok=UMYWI0xr.jpg` -> `train/Tomato Early blight leaf/early%20blight%20%283%29.jpg_itok=UMYWI0xr.jpg`
- `train/Tomato Early blight leaf/early%20blight%20%284%29.jpg?itok=gfK5C193.jpg` -> `train/Tomato Early blight leaf/early%20blight%20%284%29.jpg_itok=gfK5C193.jpg`
- `train/Tomato Early blight leaf/tomato-blight-soil-treatment-early-tomato-blight-in-a-microcosm-lower-leaves-curl-up-and-die-bulls-eye-lesions-tomato-fungus-soil-treatment.jpg` -> `train/Tomato Early blight leaf/tomato-blight-soil-treatment-early-tomato-blight-in-a-microcosm-lower-leaves-curl-up-and-d_95731b24.jpg`
- `train/Tomato Septoria leaf spot/IMG_4452_1500x1500%253E.JPG?1407883119.jpg` -> `train/Tomato Septoria leaf spot/IMG_4452_1500x1500%253E.JPG_1407883119.jpg`
- `train/Tomato Septoria leaf spot/TomatoDisease_IMG_2744_2016Jul01_original.JPG?1472858324.jpg` -> `train/Tomato Septoria leaf spot/TomatoDisease_IMG_2744_2016Jul01_original.JPG_1472858324.jpg`
- `train/Tomato Septoria leaf spot/septoria-leaf-spot-treatment-leaf-spot-septoria-leaf-spot-soil-treatment-septoria-leaf-spot-tomato-organic-treatment.jpg` -> `train/Tomato Septoria leaf spot/septoria-leaf-spot-treatment-leaf-spot-septoria-leaf-spot-soil-treatment-septoria-leaf-spo_946ae436.jpg`
- `train/Tomato leaf bacterial spot/250?cb=20100819110637.jpg` -> `train/Tomato leaf bacterial spot/250_cb=20100819110637.jpg`
- `train/Tomato leaf bacterial spot/Tomato2_original.JPG?1472597932.jpg` -> `train/Tomato leaf bacterial spot/Tomato2_original.JPG_1472597932.jpg`
- `train/Tomato leaf bacterial spot/image3_original.JPG?1472755422.jpg` -> `train/Tomato leaf bacterial spot/image3_original.JPG_1472755422.jpg`
- `train/Tomato leaf bacterial spot/image5_300x300%2523.JPG?1472755422.jpg` -> `train/Tomato leaf bacterial spot/image5_300x300%2523.JPG_1472755422.jpg`
- `train/Tomato leaf bacterial spot/latest?cb=20100808132744.jpg` -> `train/Tomato leaf bacterial spot/latest_cb=20100808132744.jpg`
- `train/Tomato leaf late blight/stock-photo-tomato-plants-infected-by-the-late-blight-plant-pathogen-phytophthora-infestans-macro-539209615.jpg` -> `train/Tomato leaf late blight/stock-photo-tomato-plants-infected-by-the-late-blight-plant-pathogen-phytophthora-infestan_48c7ea0b.jpg`
- `train/Tomato leaf late blight/tomato-late-blight-sporulation-on-a-tomato-leaflet-picture-id81781370?s=612x612.jpg` -> `train/Tomato leaf late blight/tomato-late-blight-sporulation-on-a-tomato-leaflet-picture-id81781370_s=612x612.jpg`
- `train/Tomato leaf yellow virus/latest?cb=20100719124603.jpg` -> `train/Tomato leaf yellow virus/latest_cb=20100719124603.jpg`
- `train/Tomato leaf yellow virus/leaves-curling-on-tomato-plant-characteristic-symptoms-tomato-plants-leaves-curling-down-on-tomato-plant.jpg` -> `train/Tomato leaf yellow virus/leaves-curling-on-tomato-plant-characteristic-symptoms-tomato-plants-leaves-curling-down-o_5006f3e3.jpg`
- `train/Tomato leaf yellow virus/leaves-on-tomato-plant-turning-yellow-what-does-it-mean-when-your-plant-leaves-turn-yellow-tomato-leaf-problems-a-guide-to-leaves-tomato-plant-turning-yellow.jpg` -> `train/Tomato leaf yellow virus/leaves-on-tomato-plant-turning-yellow-what-does-it-mean-when-your-plant-leaves-turn-yellow_c4cd49d1.jpg`
- `train/Tomato leaf/single-a-green-leaf-of-tomato-picture-id496662675?k=6&m=496662675&s=612x612&w=0&h=6zKfv022H_9cLQSIR_kpcOAlTeg1eIVtLBbc80PQA7Y=.jpg` -> `train/Tomato leaf/single-a-green-leaf-of-tomato-picture-id496662675_k=6&m=496662675&s=612x612&w=0&h=6zKfv022_e77ef931.jpg`
- `train/Tomato leaf/stock-vector-set-of-vector-elements-for-your-design-red-ripe-tomatoes-with-water-drops-tomato-leaves-and-tomato-203297116.jpg` -> `train/Tomato leaf/stock-vector-set-of-vector-elements-for-your-design-red-ripe-tomatoes-with-water-drops-tom_bd0a4213.jpg`
- `train/Tomato mold leaf/ArticleImage.aspx?imgid=4987.jpg` -> `train/Tomato mold leaf/ArticleImage.aspx_imgid=4987.jpg`
- `train/Tomato mold leaf/black%20leaf%20mold%20%283%29.JPG?itok=u5TDHCSM.jpg` -> `train/Tomato mold leaf/black%20leaf%20mold%20%283%29.JPG_itok=u5TDHCSM.jpg`
- `train/Tomato mold leaf/black%20leaf%20mold%20%284%29.JPG?itok=DIIUw9JU.jpg` -> `train/Tomato mold leaf/black%20leaf%20mold%20%284%29.JPG_itok=DIIUw9JU.jpg`
- `train/Tomato mold leaf/latest?cb=20100723105221.jpg` -> `train/Tomato mold leaf/latest_cb=20100723105221.jpg`
- `train/Tomato mold leaf/tomato-leaf-mold-infection-on-a-leaf-top-and-underside-picture-id81781575?s=612x612.jpg` -> `train/Tomato mold leaf/tomato-leaf-mold-infection-on-a-leaf-top-and-underside-picture-id81781575_s=612x612.jpg`
- `train/Tomato mold leaf/tomato_plants_1_original.JPG?1407178095.jpg` -> `train/Tomato mold leaf/tomato_plants_1_original.JPG_1407178095.jpg`
- `train/grape leaf black rot/3_21_14-Caption-Black-Rot-leaf-infection..jpg` -> `train/grape leaf black rot/3_21_14-Caption-Black-Rot-leaf-infection.jpg`
- `train/grape leaf black rot/IMG_0830_original.JPG?1472588083.jpg` -> `train/grape leaf black rot/IMG_0830_original.JPG_1472588083.jpg`
- `train/grape leaf black rot/black%20spot%20%2819%29.JPG?itok=mf4II8zq.jpg` -> `train/grape leaf black rot/black%20spot%20%2819%29.JPG_itok=mf4II8zq.jpg`
- `train/grape leaf black rot/image_original.jpeg?1495058317.jpg` -> `train/grape leaf black rot/image_original.jpeg_1495058317.jpg`
- `train/grape leaf black rot/image_original.jpeg?1495058318.jpg` -> `train/grape leaf black rot/image_original.jpeg_1495058318.jpg`
- `train/grape leaf/grape-leaf-isolated-cut-out-on-white-background-picture-id172320164?s=612x612.jpg` -> `train/grape leaf/grape-leaf-isolated-cut-out-on-white-background-picture-id172320164_s=612x612.jpg`
- `train/grape leaf/grape-leaves-picture-id108483523?k=6&m=108483523&s=612x612&w=0&h=hBDI-YPeBffgjjZzbHsAaCfARsflsveT1NbcncLft5Y=.jpg` -> `train/grape leaf/grape-leaves-picture-id108483523_k=6&m=108483523&s=612x612&w=0&h=hBDI-YPeBffgjjZzbHsAaCfAR_334c45ab.jpg`
- `train/grape leaf/nature-plant-grape-vine-wine-fruit-food-green-produce-agriculture-grapevine-vines-shrub-grapes-winegrowing-rebstock-flowering-plant-vitis-grape-leaves-green-grapes-swiss-francs-land-plant-grapevine-family-556232.jpg` -> `train/grape leaf/nature-plant-grape-vine-wine-fruit-food-green-produce-agriculture-grapevine-vines-shrub-gr_3466bd82.jpg`
- `train/grape leaf/young-fresh-grape-leaf-picture-id183867740?k=6&m=183867740&s=612x612&w=0&h=Q8_s3Yw7p_VKQjda-mZPl9rN4lDmpVjjbMUk95HtVFk=.jpg` -> `train/grape leaf/young-fresh-grape-leaf-picture-id183867740_k=6&m=183867740&s=612x612&w=0&h=Q8_s3Yw7p_VKQjd_c82e975f.jpg`

## 4. Train/test leakage (official split)

15 of 236 official test images (6.4%) have an exact or near-duplicate in the official training folder. The official test set is therefore not fully independent. Mitigation: the duplicate training copies are removed from training, and metrics are also reported on the 'clean test' subset.

| Test image | Duplicate in train | Hamming |
|---|---|---|
| `test/Blueberry leaf/blueberry-leaves-normal-above-and-iron-deficient-below-bgahf8.jpg` | `train/Blueberry leaf/blueberry-leaves-normal-above-and-iron-deficient-below-bgahf8.jpg` | 0 (identical) |
| `test/Corn Gray leaf spot/IMG_42231.jpg` | `train/Corn leaf blight/IMG_42231.jpg` | 0 (identical) |
| `test/Corn leaf blight/2015070295153021.jpg` | `train/Corn Gray leaf spot/2015070295153021.jpg` | 0 (identical) |
| `test/Corn leaf blight/corn-gray-leaf-spot-f4.jpg` | `train/Corn Gray leaf spot/corn-gray-leaf-spot-f4.jpg` | 0 (identical) |
| `test/Potato leaf early blight/backus-056-potato-blight.jpg` | `train/Potato leaf late blight/backus-056-potato-blight.jpg` | 0 (identical) |
| `test/Potato leaf late blight/1421_0.jpeg?itok=FMtmgePj.jpg` | `train/Potato leaf early blight/1421_0.jpeg?itok=FMtmgePj.jpg` | 0 (identical) |
| `test/Potato leaf late blight/5816740026_d42ef24413_Phytophthora-Infestans.jpg` | `train/Potato leaf early blight/5816740026_d42ef24413_Phytophthora-Infestans.jpg` | 0 (identical) |
| `test/Potato leaf late blight/irish-blight-symptoms-on-potato-leaves-atmf8b.jpg` | `train/Potato leaf early blight/irish-blight-symptoms-on-potato-leaves-atmf8b.jpg` | 0 (identical) |
| `test/Tomato Septoria leaf spot/early-blight-septoria-ls-fig-3.jpg` | `train/Tomato Septoria leaf spot/early-blight-septoria-ls-fig-3.jpg` | 0 (identical) |
| `test/Tomato leaf bacterial spot/tomato_V8.jpg` | `train/Tomato Septoria leaf spot/tomato_V8.jpg` | 0 (identical) |
| `test/Tomato leaf yellow virus/tylcv-seminar-1-638.jpg` | `train/Tomato leaf yellow virus/tylcv-seminar-1-638.jpg` | 0 (identical) |
| `test/Potato leaf early blight/earlyblightpotato.jpg` | `train/Tomato Early blight leaf/earlyblightpotato.jpg` | 0 |
| `test/Potato leaf late blight/5816740026_d42ef24413_Phytophthora-Infestans.jpg` | `train/Tomato leaf late blight/tomato-late-blight-foliar-lesions_Scot-Nelson_CC-BY-SA-2.0.jpg` | 0 |
| `test/Tomato leaf bacterial spot/07.17.18-Common_Tomato_Diseases_Canker-258x300.jpg` | `train/Tomato leaf bacterial spot/bacterial-canker3x2400-2ia1kgd.jpg` | 0 |
| `test/Tomato leaf late blight/18c.jpg` | `train/Tomato leaf late blight/late_blight1.jpg` | 0 |
| `test/grape leaf/depositphotos_6898486-stock-photo-grape-leaves.jpg` | `train/grape leaf/grape-leave-clipping-path-3817989.jpg` | 6 |

## 5. Duplicates with conflicting labels

- `test/Corn Gray leaf spot/IMG_42231.jpg`; `train/Corn leaf blight/IMG_42231.jpg`
- `test/Corn leaf blight/2015070295153021.jpg`; `train/Corn Gray leaf spot/2015070295153021.jpg`
- `test/Corn leaf blight/corn-gray-leaf-spot-f4.jpg`; `train/Corn Gray leaf spot/corn-gray-leaf-spot-f4.jpg`
- `test/Potato leaf early blight/backus-056-potato-blight.jpg`; `train/Potato leaf late blight/backus-056-potato-blight.jpg`
- `test/Potato leaf early blight/earlyblightpotato.jpg`; `train/Tomato Early blight leaf/earlyblightpotato.jpg`
- `test/Potato leaf late blight/1421_0.jpeg?itok=FMtmgePj.jpg`; `train/Potato leaf early blight/1421_0.jpeg?itok=FMtmgePj.jpg`
- `test/Potato leaf late blight/5816740026_d42ef24413_Phytophthora-Infestans.jpg`; `train/Potato leaf early blight/5816740026_d42ef24413_Phytophthora-Infestans.jpg`; `train/Tomato leaf late blight/tomato-late-blight-foliar-lesions_Scot-Nelson_CC-BY-SA-2.0.jpg`
- `test/Potato leaf late blight/irish-blight-symptoms-on-potato-leaves-atmf8b.jpg`; `train/Potato leaf early blight/irish-blight-symptoms-on-potato-leaves-atmf8b.jpg`
- `test/Tomato leaf bacterial spot/tomato_V8.jpg`; `train/Tomato Septoria leaf spot/tomato_V8.jpg`
- `train/Bell_pepper leaf spot/Septoria-leaf-spot.jpg`; `train/Tomato Septoria leaf spot/tomato-blight-treatment-blight.jpg`
- `train/Corn Gray leaf spot/gls99-anamosa.jpg`; `train/Corn leaf blight/gls99-anamosa-400x334.jpg`
- `train/Potato leaf early blight/14321627273_58d893c3e2_potato-plant.jpg`; `train/Potato leaf late blight/14321627273_58d893c3e2_b.jpg`
- `train/Potato leaf early blight/18028_1.jpg`; `train/Potato leaf late blight/24064_1.jpg`
- `train/Potato leaf early blight/2OBH_29_Gardening_early_blight.jpg`; `train/Tomato Early blight leaf/Early_Blight_of_Tomato1687.jpg`
- `train/Potato leaf early blight/36-early-blight-concentric-rings.jpg`; `train/Tomato Early blight leaf/EBTomato.jpg`; `train/Tomato Early blight leaf/tomatoblight.jpg`
- `train/Potato leaf early blight/45035_1.jpg`; `train/Potato leaf late blight/Late+blight+on+potato.jpg`
- `train/Potato leaf early blight/Blght.jpg`; `train/Tomato leaf late blight/LBleaf2INIA_0.jpg`
- `train/Potato leaf early blight/Early-Blight-Leaves-56a348bf3df78cf7727cb35e.jpg`; `train/Tomato leaf late blight/Pest2369.jpg`
- `train/Potato leaf early blight/IMG_9055.JPG.jpg`; `train/Tomato Septoria leaf spot/caf212ccf4696675469a0beaa9e57213.jpg`
- `train/Potato leaf early blight/backus-045-potato-blight.jpg`; `train/Tomato leaf late blight/a7710b5901ba1f8e9759ef7576cd9f09.jpg`
- `train/Potato leaf early blight/early-blight-closeup-NCSU.jpg`; `train/Tomato Early blight leaf/early-blight-closeup-sm.jpg`
- `train/Potato leaf late blight/IMG_5813-1024x768.jpg`; `train/Tomato leaf late blight/IMG_5813.jpg`
- `train/Potato leaf late blight/Jessore-potato-late-blight-8-2h2fdkl.jpg`; `train/Tomato leaf late blight/symptoms_of_late_blight_0.jpg`
- `train/Potato leaf late blight/Symptom_potato_late_blight.jpg`; `train/Tomato Early blight leaf/126689-004-D622CD2F.jpg`
- `train/Tomato Early blight leaf/MPC105550.jpg.rendition.largest.ss.jpg`; `train/Tomato Septoria leaf spot/MPC105550.jpg.rendition.largest.550.jpg`
- `train/Tomato Early blight leaf/b54d0e40027ff5e90e8ba7e1e9abf9bd--garden-guide-garden-ideas.jpg`; `train/Tomato Septoria leaf spot/b54d0e40027ff5e90e8ba7e1e9abf9bd.jpg`
- `train/Tomato Early blight leaf/p1020084s.jpg`; `train/Tomato leaf late blight/tomato_late-blight_04_zoom.jpg`
- `train/Tomato Septoria leaf spot/Sept9-300x225.jpg`; `train/Tomato leaf bacterial spot/FS547-4-big.jpg`
- `train/Tomato Septoria leaf spot/Tomato%20bacterial%20spot%20closeup-050S.JPG.jpg`; `train/Tomato leaf bacterial spot/RyBx7MH.jpg`
- `train/Tomato leaf mosaic virus/ab40cce958c60d8b6e0ec2e4fdb8f526.jpg`; `train/Tomato leaf yellow virus/Tomato2.jpg`
- `train/Tomato leaf yellow virus/tomato-yellow-leaf-curl-disease.jpg`; `train/Tomato mold leaf/tylc.jpg`

## 6. Duplicates within the same split

56 pairs. Only one copy of each group is used for training.

- `train/Potato leaf early blight/18028_1.jpg` ~ `train/Potato leaf late blight/24064_1.jpg` (Hamming 0)
- `train/Apple Scab Leaf/Apple-Scab1.jpg` ~ `train/Apple Scab Leaf/applescab.jpg` (Hamming 0)
- `train/Apple leaf/4633813-sweet-apple-with-leaf.jpg` ~ `train/Apple leaf/stock-photo-sweet-apple-with-leaf-111143150.jpg` (Hamming 6)
- `train/Apple rust leaf/20130802_111648.jpg` ~ `train/Apple rust leaf/thumb-20130802_111648.jpg` (Hamming 2)
- `train/Bell_pepper leaf spot/Septoria-leaf-spot.jpg` ~ `train/Tomato Septoria leaf spot/tomato-blight-treatment-blight.jpg` (Hamming 2)
- `train/Bell_pepper leaf spot/green-pepper-plant-diseases-bacterial-spot-on-pepper-plant-green-pepper-plant-diseases-photos.jpg` ~ `train/Bell_pepper leaf spot/peppers_bacterial_spot_zoom.jpg` (Hamming 0)
- `train/Bell_pepper leaf spot/image_1500x1500%253E.jpeg?1467983528.jpg` ~ `train/Bell_pepper leaf spot/image_original.jpeg?1472603886.jpg` (Hamming 0)
- `train/Bell_pepper leaf spot/image_1500x1500%253E.jpeg?1472603885.jpg` ~ `train/Bell_pepper leaf spot/image_original.jpeg?1472603885.jpg` (Hamming 0)
- `train/Corn Gray leaf spot/gls99-anamosa.jpg` ~ `train/Corn leaf blight/gls99-anamosa-400x334.jpg` (Hamming 0)
- `train/Corn leaf blight/28430_rel.jpg` ~ `train/Corn leaf blight/28430_web.jpg` (Hamming 0)
- `train/Corn leaf blight/Corn-gray-leaf-spot-8-14-15-F1.jpg` ~ `train/Corn leaf blight/corn_gray_leaf_spot.jpg` (Hamming 4)
- `train/Corn leaf blight/Figure-2-.jpg` ~ `train/Corn leaf blight/Northern-corn-leaf-blight-NM-F2.jpg` (Hamming 0)
- `train/Corn leaf blight/bacterial-corn-1.jpg` ~ `train/Corn leaf blight/bacterial-corn-300x300.jpg` (Hamming 0)
- `train/Corn leaf blight/corn-short-backlit-Xanth-lesions-halos-f2-.jpg` ~ `train/Corn leaf blight/corn-short-backlit-Xanth-lesions-halos-f2.jpg` (Hamming 6)
- `train/Corn rust leaf/Corn-Common-Rust-300x225.jpg` ~ `train/Corn rust leaf/Corn-Common-Rust.jpg` (Hamming 2)
- `train/Peach leaf/fresh-peach-fruits-green-leaves-15654533.jpg` ~ `train/Peach leaf/stock-photo-fresh-peach-fruits-with-green-leaves-isolated-on-white-background-59305621.jpg` (Hamming 6)
- `train/Peach leaf/stock-photo-two-peach-leaves-isolated-on-white-311533217.jpg` ~ `train/Peach leaf/two-peach-leaves-isolated-on-white-picture-id519433636.jpg` (Hamming 4)
- `train/Potato leaf early blight/14321627273_58d893c3e2_potato-plant.jpg` ~ `train/Potato leaf late blight/14321627273_58d893c3e2_b.jpg` (Hamming 0)
- `train/Potato leaf early blight/2OBH_29_Gardening_early_blight.jpg` ~ `train/Tomato Early blight leaf/Early_Blight_of_Tomato1687.jpg` (Hamming 2)
- `train/Potato leaf early blight/36-early-blight-concentric-rings.jpg` ~ `train/Tomato Early blight leaf/EBTomato.jpg` (Hamming 0)
- `train/Potato leaf early blight/36-early-blight-concentric-rings.jpg` ~ `train/Tomato Early blight leaf/tomatoblight.jpg` (Hamming 0)
- `train/Potato leaf early blight/45035_1.jpg` ~ `train/Potato leaf late blight/Late+blight+on+potato.jpg` (Hamming 0)
- `train/Potato leaf early blight/5816740026_d42ef24413_Phytophthora-Infestans.jpg` ~ `train/Tomato leaf late blight/tomato-late-blight-foliar-lesions_Scot-Nelson_CC-BY-SA-2.0.jpg` (Hamming 0)
- `train/Potato leaf early blight/Blght.jpg` ~ `train/Tomato leaf late blight/LBleaf2INIA_0.jpg` (Hamming 0)
- `train/Potato leaf early blight/Early-Blight-Leaves-56a348bf3df78cf7727cb35e.jpg` ~ `train/Tomato leaf late blight/Pest2369.jpg` (Hamming 0)
- `train/Potato leaf early blight/IMG_9055.JPG.jpg` ~ `train/Tomato Septoria leaf spot/caf212ccf4696675469a0beaa9e57213.jpg` (Hamming 0)
- `train/Potato leaf early blight/backus-045-potato-blight.jpg` ~ `train/Tomato leaf late blight/a7710b5901ba1f8e9759ef7576cd9f09.jpg` (Hamming 0)
- `train/Potato leaf early blight/early-blight-closeup-NCSU.jpg` ~ `train/Tomato Early blight leaf/early-blight-closeup-sm.jpg` (Hamming 0)
- `train/Potato leaf late blight/IMG_5813-1024x768.jpg` ~ `train/Tomato leaf late blight/IMG_5813.jpg` (Hamming 2)
- `train/Potato leaf late blight/Jessore-potato-late-blight-8-2h2fdkl.jpg` ~ `train/Tomato leaf late blight/symptoms_of_late_blight_0.jpg` (Hamming 0)
- `train/Potato leaf late blight/Symptom_potato_late_blight.jpg` ~ `train/Tomato Early blight leaf/126689-004-D622CD2F.jpg` (Hamming 0)
- `train/Potato leaf late blight/b3a52d4eda0deedc34260c4dee847a5b.jpg` ~ `train/Potato leaf late blight/early_blight.jpg` (Hamming 0)
- `train/Raspberry leaf/579a1aa0c6b3fd0354d1a6b57a40ac42--red-raspberry-medicinal-plants.jpg` ~ `train/Raspberry leaf/Raspberry-Suckers1.jpg` (Hamming 0)
- `train/Soyabean leaf/fresh-soy-leaves-white-46020567.jpg` ~ `train/Soyabean leaf/stock-photo-fresh-soy-leaves-isolated-on-white-224197243.jpg` (Hamming 4)
- `train/Squash Powdery mildew leaf/6c460a55e7e8607e922d98e1416448d4.jpg` ~ `train/Squash Powdery mildew leaf/Aug+16+2010+051.jpg` (Hamming 0)
- `train/Squash Powdery mildew leaf/squash-plant-identification-squash-powdery-mildew-garden-squash-varieties-pictures.jpg` ~ `train/Squash Powdery mildew leaf/squash-powdery-mildew.jpg` (Hamming 0)
- `train/Tomato Early blight leaf/3606630.jpg` ~ `train/Tomato Early blight leaf/early-blight-pp-labeled_orig.jpg` (Hamming 4)
- `train/Tomato Early blight leaf/EBTomato.jpg` ~ `train/Tomato Early blight leaf/tomatoblight.jpg` (Hamming 0)
- `train/Tomato Early blight leaf/Early-bligh_t.jpg` ~ `train/Tomato Early blight leaf/Early-blight.jpg` (Hamming 0)
- `train/Tomato Early blight leaf/MPC105550.jpg.rendition.largest.ss.jpg` ~ `train/Tomato Septoria leaf spot/MPC105550.jpg.rendition.largest.550.jpg` (Hamming 0)
- `train/Tomato Early blight leaf/b54d0e40027ff5e90e8ba7e1e9abf9bd--garden-guide-garden-ideas.jpg` ~ `train/Tomato Septoria leaf spot/b54d0e40027ff5e90e8ba7e1e9abf9bd.jpg` (Hamming 0)
- `train/Tomato Early blight leaf/confused-bacterial-canker-early-blight-zoom.JPG.jpg` ~ `train/Tomato Early blight leaf/tomato_D2b-Early-blight---RPitblado_zoom.jpg` (Hamming 4)
- `train/Tomato Early blight leaf/p1020084s.jpg` ~ `train/Tomato leaf late blight/tomato_late-blight_04_zoom.jpg` (Hamming 0)
- `train/Tomato Septoria leaf spot/5c77186a4ea326e5495c9d03cd89ce16.jpg` ~ `train/Tomato Septoria leaf spot/eb56b488e349c2de423ab6afbcc4bd5b.jpg` (Hamming 0)
- `train/Tomato Septoria leaf spot/Sept9-300x225.jpg` ~ `train/Tomato leaf bacterial spot/FS547-4-big.jpg` (Hamming 0)
- `train/Tomato Septoria leaf spot/Septoria-Tomato.jpg` ~ `train/Tomato Septoria leaf spot/tomatofactsheet.png.png` (Hamming 2)
- `train/Tomato Septoria leaf spot/Tomato%20bacterial%20spot%20closeup-050S.JPG.jpg` ~ `train/Tomato leaf bacterial spot/RyBx7MH.jpg` (Hamming 0)
- `train/Tomato Septoria leaf spot/gray-leaf-spot.jpg` ~ `train/Tomato Septoria leaf spot/xgray-leaf-spot.jpg.pagespeed.ic.ltF8KfKtQ1.jpg` (Hamming 0)
- `train/Tomato leaf bacterial spot/BCH%20medium%20thumbnail%20for%20upload%20%2814%29.jpg` ~ `train/Tomato leaf bacterial spot/BCH%20small%20thumbnail%20for%20upload%20%2814%29.jpg` (Hamming 0)
- `train/Tomato leaf late blight/20150619d.jpg` ~ `train/Tomato leaf late blight/IMG_5360.jpg` (Hamming 0)
- `train/Tomato leaf late blight/924977LateBlightLeaf.jpg` ~ `train/Tomato leaf late blight/LateBlightLeaf.jpg` (Hamming 0)
- `train/Tomato leaf late blight/TomatoLateBlight-3-Underside-2ebj05b-300x225.jpg` ~ `train/Tomato leaf late blight/symptoms_of_late_blight.jpg2__0.jpg` (Hamming 2)
- `train/Tomato leaf mosaic virus/ab40cce958c60d8b6e0ec2e4fdb8f526.jpg` ~ `train/Tomato leaf yellow virus/Tomato2.jpg` (Hamming 4)
- `train/Tomato leaf yellow virus/TYLCVDFerrinlr.jpg` ~ `train/Tomato leaf yellow virus/tomato-plant-virus-tomato-yellow-leaf-curl-virus-tomato-plant-disease-mosaic-virus.jpg` (Hamming 0)
- `train/Tomato leaf yellow virus/tomato-yellow-leaf-curl-disease.jpg` ~ `train/Tomato mold leaf/tylc.jpg` (Hamming 0)
- `train/grape leaf black rot/image66.jpg` ~ `train/grape leaf black rot/muscals2.jpg` (Hamming 0)

## 7. Class imbalance and tiny classes

Largest class: 180 training images; smallest: 2. Class-weighted loss is used during training. Classes with very small test sets (fewer than 10 images) produce unstable per-class metrics; see the evaluation report.

Unsupported classes (excluded from the model):
- Tomato two spotted spider mites leaf

## 8. Other known PlantDoc characteristics

- Images were scraped from the internet: varying resolution, watermarks, collages, text overlays and illustrations are present.
- Several 'healthy' classes (e.g. Apple leaf, Tomato leaf) are named only by crop; they mean *healthy leaf*.
- Near-duplicate detection uses a 64-bit DCT perceptual hash; heavily cropped or mirrored copies of the same photo may not be detected.
