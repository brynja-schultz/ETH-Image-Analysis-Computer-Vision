import numpy as np

class ImageCompressor:
    """
      This class is responsible to
          1. Learn the codebook given the training images
          2. Compress an input image using the learnt codebook
    """
    def __init__(self):
        """
        Feel free to add any number of parameters here.
        But be sure to set default values. Those will be used on the evaluation server
        """
        
        # Here you can set some parameters of your algorithm, e.g.
        self.dtype = np.float16 # MEMORY SIZE OF EACH NUMBER
        self.n_components = 20 # NUM OF COMPONENTS TO KEEP --> CHANGE WHILE TESTING
        self.mean_image = None # MEAN TRAINING IMAGE (mean of all images at each spot)
        self.components = None # MATRIX OF PATTERNS


    def get_codebook(self):
        """ Codebook contains all information needed for compression/reconstruction """
        
        # TODO ...
        codebook = np.concatenate([self.mean_image, self.components], axis = 1) # CONCATENATE MEAN + COMPONENTS
        return codebook.astype(self.dtype)

    def train(self, train_images):
        """
        Training phase of your algorithm - e.g. here you can perform PCA on training data
        
        Args:
            train_images  ... A list of NumPy arrays.
                              Each array is an image of shape H x W x C, i.e. 96 x 96 x 3
        """
        N = len(train_images) # NUM OF TRAINING IMAGES
        
        # TODO ...

        flattened_images = np.stack([img.flatten() for img in train_images], axis = 1).astype(np.float32) # CONVERT EACH IMG TO 1-D VECTOR, 1 COLUMN = 1 IMAGE
        self.mean_image = np.mean(flattened_images, axis = 1, keepdims=True) # TAKE AVG OVER EACH ROW
        demeaned_images = flattened_images - self.mean_image # HOW MUCH EACH IMAGE DIFFERS FROM AVG
        
        # SINGULAR VALUE DECOMPOSTION (SVD)
        """
          X = U * S * V^T 

          X: demeaned images
          U: matrix of N principal directions / basic image patterns
              Row: particular pixel & rgb 
              Column: learned image pattern
          S: diagonal matrix of square root of principal eigenvalues / importance of each pattern
          V: rotation matrix / how patterns are combined across training images
          V^T: transpose of V
        """
        u, s, v_t = np.linalg.svd(demeaned_images, full_matrices = False)
        self.components = u[:, :self.n_components] # KEEP ALL ROWS + FIRST n_components COLUMNS

    def compress(self, test_image):
        """ Given an array of shape H x W x C return compressed code """

        # TODO
        """
            PCA PROJECTION EQUATION

          z = U^T * x

          z: weight of each pattern in test image / test_code
          U: learned image patterns / self.components 
          U^T: self.components.T
          x: demeaned test image / flattened_image - self.mean_image

        """
        flattened_image = test_image.flatten().astype(np.float32).reshape(-1, 1)
        x = flattened_image - self.mean_image
        u_t = self.components.T
        # test_code = np.array([])
        test_code = np.dot(u_t, x) 

        return test_code.flatten().astype(self.dtype)


class ImageReconstructor:
    """ This class is used on the server to reconstruct images """
    def __init__(self, codebook):
        """ The only information this class may receive is the codebook """
        self.codebook = codebook
        self.mean_image = self.codebook[:, :1].astype(np.float32)
        self.components = self.codebook[:, 1:].astype(np.float32)

    def reconstruct(self, test_code):
        """ Given a compressed code of shape K, reconstruct the original image """
        
        # TODO
        """
          x = U * z + mu

          x: reconstructed image
          U: self.components
          z: test_code
          mu: self.mean_image
        """
        z = test_code.reshape(-1, 1).astype(np.float32)
        reconstructed_image = np.dot(self.components, z) + self.mean_image
        reconstructed_image = np.clip(reconstructed_image, 0, 255)
        reconstructed_image = reconstructed_image.reshape(96, 96, 3).astype(np.uint8)

        return reconstructed_image